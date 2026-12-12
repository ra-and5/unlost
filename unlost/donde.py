"""¿Dónde estoy? GeoCLIP da los 3 puntos más probables de la foto, el código
decide si se fía por lo lejos que caen unos de otros y Nominatim
(OpenStreetMap) pone nombre al punto. Con un vídeo, GeoCLIP mira un
fotograma por segundo y el código junta sus puntos por votación."""

import json
import math
import urllib.request
from pathlib import Path

from unlost.cambio import ESPERA  # los mismos 5 s que el cambio de moneda

# Si alguno de los otros dos puntos cae más lejos del primero, Unlost duda. Es
# el tamaño de un área metropolitana, así que dentro la ciudad es fiable.
UMBRAL_DUDA_KM = 25


def distancia_km(a: tuple, b: tuple) -> float:
    """Distancia sobre la Tierra entre dos puntos (lat, lon, ...), con la fórmula del haversine."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def duda(puntos: list[tuple]) -> tuple[bool, float, str]:
    """Si duda, la distancia mayor del primer punto a los otros y el motivo.
    No mira la probabilidad, que con GeoCLIP es baja siempre."""
    lejos = max(distancia_km(puntos[0], p) for p in puntos[1:])
    if lejos > UMBRAL_DUDA_KM:
        return True, lejos, f"un punto cae a {lejos:.0f} km del primero, más de {UMBRAL_DUDA_KM} km"
    return False, lejos, f"los 3 puntos caen a {lejos:.0f} km o menos del primero"


# Con un vídeo, un fotograma por segundo y como mucho 10, repartidos por todo
# el vídeo, para no gastar GPU con vídeos largos.
EXTENSIONES_VIDEO = (".mp4", ".mov", ".webm", ".avi", ".mkv", ".m4v")
CADA_S = 1.0
MAX_FOTOGRAMAS = 10


def es_video(ruta: str) -> bool:
    return Path(ruta).suffix.lower() in EXTENSIONES_VIDEO


def elegir_fotogramas(total: int, fps: float, cada_s: float = CADA_S, maximo: int = MAX_FOTOGRAMAS) -> list[int]:
    """Qué fotogramas se miran: uno cada `cada_s` segundos y, si salen más de
    `maximo`, `maximo` repartidos de principio a fin."""
    paso = max(1, round((fps or 30) * cada_s))
    indices = list(range(0, total, paso))
    if len(indices) > maximo:
        indices = [indices[round(i * (len(indices) - 1) / (maximo - 1))] for i in range(maximo)]
    return indices


def sacar_fotogramas(video: str, carpeta: str) -> list[str]:
    """Guarda en `carpeta` los fotogramas que se miran y devuelve sus rutas.
    Si no se puede leer el vídeo, la lista sale vacía."""
    import cv2  # aquí dentro, para probar Unlost sin OpenCV

    Path(carpeta).mkdir(parents=True, exist_ok=True)
    captura = cv2.VideoCapture(video)
    indices = elegir_fotogramas(int(captura.get(cv2.CAP_PROP_FRAME_COUNT)), captura.get(cv2.CAP_PROP_FPS))
    rutas = []
    for n, indice in enumerate(indices):
        captura.set(cv2.CAP_PROP_POS_FRAMES, indice)
        leido, fotograma = captura.read()
        if leido:
            ruta = str(Path(carpeta) / f"{Path(video).stem}_{n + 1:02d}.jpg")
            cv2.imwrite(ruta, fotograma)
            rutas.append(ruta)
    captura.release()
    return rutas


def juntar_fotogramas(puntos: list[tuple]) -> tuple[int, int]:
    """Con el punto más probable de cada fotograma, cuál es el centro y cuántos
    caen a UMBRAL_DUDA_KM o menos de él, él incluido. El centro es el que tiene
    más cerca, y con empate el de más probabilidad. No se hace la media, porque
    de dos ciudades lejanas puede caer en el mar."""
    cerca = [sum(distancia_km(p, q) <= UMBRAL_DUDA_KM for q in puntos) for p in puntos]
    centro = max(range(len(puntos)), key=lambda i: (cerca[i], puntos[i][2]))
    return centro, cerca[centro]


def duda_video(puntos: list[tuple]) -> tuple[bool, int, int, float, str]:
    """Si duda, el centro, cuántos coinciden, la distancia mayor al centro y el
    motivo. Duda si no coinciden más de la mitad de los fotogramas."""
    centro, coinciden = juntar_fotogramas(puntos)
    lejos = max(distancia_km(puntos[centro], p) for p in puntos)
    cuenta = f"{coinciden} de {len(puntos)} fotogramas caen a {UMBRAL_DUDA_KM} km o menos del centro"
    if coinciden * 2 <= len(puntos):
        return True, centro, coinciden, lejos, cuenta + ", no más de la mitad"
    return False, centro, coinciden, lejos, cuenta


URL_NOMBRE = ("https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}"
              "&format=jsonv2&zoom=14&accept-language={idioma}")
AGENTE = "unlost-practica-ipm"  # Nominatim pide que cada aplicación se identifique
# Los campos de la dirección, del que más vale al que menos. Cada país usa unos.
CAMPOS_CIUDAD = ("city", "town", "village", "municipality")
CAMPOS_ZONA = ("neighbourhood", "quarter", "suburb", "city_district")


def pedir_nombre(lat: float, lon: float, idioma: str) -> dict:
    peticion = urllib.request.Request(URL_NOMBRE.format(lat=lat, lon=lon, idioma=idioma), headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(peticion, timeout=ESPERA) as respuesta:
        return json.load(respuesta)


def nombre_del_punto(lat: float, lon: float, idioma: str, pedir=pedir_nombre) -> tuple:
    """La ciudad y la zona del punto en el idioma del perfil, y por qué no hay
    nombre si Nominatim falla. La zona es el barrio, no el monumento más cercano,
    porque GeoCLIP se equivoca en uno o dos km."""
    try:
        direccion = pedir(lat, lon, idioma)["address"]
    except Exception as error:
        return None, None, f"Nominatim falló, {type(error).__name__}: {error}"
    ciudad = next((direccion[c] for c in CAMPOS_CIUDAD if c in direccion), None)
    zona = next((direccion[c] for c in CAMPOS_ZONA if c in direccion), None)
    if ciudad is None:
        # Un país sin ciudad, como el Vaticano en la prueba de Colab. Se
        # dice el país, sin zona.
        ciudad, zona = direccion.get("country"), None
    if ciudad is None:
        return None, None, "Nominatim no dio ninguna ciudad ni país"
    return ciudad, zona, None


# Lo que dice Unlost. Plantillas del idioma, ninguna de un sitio concreto: el
# nombre sale siempre del punto.
FRASES_DONDE = {
    "es": {
        "zona": "Estás en {ciudad}, cerca de {zona}.",
        "ciudad": "Estás en {ciudad}.",
        "sin_nombre": "Estás aquí.",
        "duda": "No estoy seguro de dónde estás. Hazle una foto a algo reconocible, "
                "como un monumento o un cartel con el nombre de la calle.",
        "sin_foto": "Hazle una foto a lo que tienes delante y te digo dónde estás.",
        "sin_video": "No he podido ver el vídeo. Hazle una foto a lo que tienes delante y te digo dónde estás.",
    },
    "en": {
        "zona": "You're in {ciudad}, near {zona}.",
        "ciudad": "You're in {ciudad}.",
        "sin_nombre": "You're here.",
        "duda": "I'm not sure where you are. Take a photo of something recognisable, "
                "like a monument or a street sign.",
        "sin_foto": "Take a photo of what's in front of you and I'll tell you where you are.",
        "sin_video": "I couldn't see the video. Take a photo of what's in front of you and I'll tell you where you are.",
    },
}


def frase_del_sitio(ciudad: str | None, zona: str | None, idioma: str) -> str:
    frases = FRASES_DONDE[idioma]
    if ciudad is None:
        return frases["sin_nombre"]
    if zona is None or zona == ciudad:
        return frases["ciudad"].format(ciudad=ciudad)
    return frases["zona"].format(ciudad=ciudad, zona=zona)


MODELO_GEO = "GeoCLIP 1.3.0"
_geoclip = None  # se carga la primera vez que hace falta


def puntos_geoclip(foto: str) -> list[tuple]:
    """Los 3 puntos más probables de la foto, (lat, lon, probabilidad), el primero el más probable."""
    global _geoclip
    if _geoclip is None:
        # Import aquí dentro para poder probar Unlost sin geoclip ni torch.
        import torch
        from geoclip import GeoCLIP

        _geoclip = GeoCLIP().to("cuda" if torch.cuda.is_available() else "cpu")
    gps, prob = _geoclip.predict(foto, top_k=3)
    return [(lat, lon, p) for (lat, lon), p in zip(gps.tolist(), prob.tolist())]


def pintar_mapa(puntos: list[tuple], salida: str) -> str:
    """Guarda un mapa de OpenStreetMap con los puntos (los 3 de una foto o uno
    por fotograma), el primero en rojo y más grande. El encuadre lo elige
    staticmap para que quepan todos."""
    from staticmap import CircleMarker, StaticMap

    mapa = StaticMap(640, 420, padding_x=40, padding_y=40, headers={"User-Agent": AGENTE})
    for i in reversed(range(len(puntos))):  # el primero, el último, para que quede encima
        lat, lon, _ = puntos[i]
        mapa.add_marker(CircleMarker((lon, lat), "#d22828" if i == 0 else "#8c8c8c", 18 if i == 0 else 12))
    mapa.render().save(salida)
    return salida
