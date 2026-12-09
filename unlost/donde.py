"""¿Dónde estoy? GeoCLIP da los 3 puntos más probables de la foto, el código
decide si se fía por lo lejos que caen unos de otros y Nominatim
(OpenStreetMap) pone nombre al punto."""

import json
import math
import urllib.request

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
    },
    "en": {
        "zona": "You're in {ciudad}, near {zona}.",
        "ciudad": "You're in {ciudad}.",
        "sin_nombre": "You're here.",
        "duda": "I'm not sure where you are. Take a photo of something recognisable, "
                "like a monument or a street sign.",
        "sin_foto": "Take a photo of what's in front of you and I'll tell you where you are.",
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
    """Guarda un mapa de OpenStreetMap con los 3 puntos, el primero en rojo y
    más grande. El encuadre lo elige staticmap para que quepan los 3."""
    from staticmap import CircleMarker, StaticMap

    mapa = StaticMap(640, 420, padding_x=40, padding_y=40, headers={"User-Agent": AGENTE})
    for i in (2, 1, 0):  # el primero, el último, para que quede encima
        lat, lon, _ = puntos[i]
        mapa.add_marker(CircleMarker((lon, lat), "#d22828" if i == 0 else "#8c8c8c", 18 if i == 0 else 12))
    mapa.render().save(salida)
    return salida
