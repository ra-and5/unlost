"""¿Dónde estoy? GeoCLIP da los 3 puntos más probables de la foto y el código
decide si se fía por lo lejos que caen unos de otros."""

import math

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
