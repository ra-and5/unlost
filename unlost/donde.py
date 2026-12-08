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
        return None, None, "Nominatim no dio ninguna ciudad"
    return ciudad, zona, None
