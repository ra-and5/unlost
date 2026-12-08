"""¿Dónde estoy?, con puntos, servicios y modelos de mentira, sin red ni GPU."""

import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from unlost import donde
from unlost.donde import AGENTE, FRASES_DONDE, UMBRAL_DUDA_KM, URL_NOMBRE, distancia_km, duda, frase_del_sitio, nombre_del_punto, pintar_mapa, puntos_geoclip

ROMA = (41.9028, 12.4964)
MADRID = (40.4168, -3.7038)


def test_distancia_de_roma_a_madrid():
    assert distancia_km(ROMA, MADRID) == pytest.approx(1365, rel=0.01)
    assert distancia_km(ROMA, ROMA) == 0


def test_criterio_4_puntos_juntos_con_probabilidad_baja_no_duda():
    # Panteón, Piazza Navona y Trevi, con las probabilidades bajas de GeoCLIP.
    puntos = [(41.8986, 12.4769, 0.006), (41.8992, 12.4731, 0.005), (41.9009, 12.4833, 0.004)]
    dudo, lejos, motivo = duda(puntos)
    assert not dudo
    assert lejos < 1
    assert "1 km o menos" in motivo


def test_criterio_4_puntos_en_paises_distintos_duda():
    # Roma, Alemania y Francia, como el callejón de Trastevere.
    puntos = [(41.889, 12.469, 0.004), (50.94, 6.96, 0.004), (48.85, 2.35, 0.003)]
    dudo, lejos, motivo = duda(puntos)
    assert dudo
    assert lejos == pytest.approx(max(distancia_km(puntos[0], p) for p in puntos[1:]))
    assert f"más de {UMBRAL_DUDA_KM} km" in motivo


@pytest.mark.parametrize("km, dudo", [(UMBRAL_DUDA_KM - 1, False), (UMBRAL_DUDA_KM + 1, True)])
def test_justo_por_debajo_y_por_encima_del_umbral(km, dudo):
    # Un grado de latitud son unos 111,2 km.
    otro = (ROMA[0] + km / 111.19, ROMA[1])
    assert duda([ROMA, ROMA, otro])[0] is dudo


# Respuestas de Nominatim de mentira, con los campos que da en cada ciudad.
def nominatim(direccion):
    return lambda lat, lon, idioma: {"address": dict(direccion, country="x")}


def nominatim_que_falla(lat, lon, idioma):
    raise OSError("sin conexión")


def test_criterio_2_ciudad_y_barrio_de_roma():
    pedir = nominatim({"quarter": "Pigna", "suburb": "Municipio Roma I", "city": "Roma"})
    assert nombre_del_punto(41.8986, 12.4769, "es", pedir) == ("Roma", "Pigna", None)


def test_el_barrio_mas_pequeno_va_primero():
    pedir = nominatim({"neighbourhood": "Sol", "suburb": "Centro", "city": "Madrid"})
    assert nombre_del_punto(40.4168, -3.7038, "es", pedir)[1] == "Sol"


def test_criterio_3_madrid_en_ingles_y_sin_barrio():
    recibido = []

    def pedir(lat, lon, idioma):
        recibido.append(idioma)
        return {"address": {"city": "Madrid", "country": "Spain"}}

    assert nombre_del_punto(40.4168, -3.7038, "en", pedir) == ("Madrid", None, None)
    assert recibido == ["en"]


def test_un_pueblo_cuenta_como_ciudad():
    assert nombre_del_punto(0, 0, "es", nominatim({"town": "Sintra"}))[0] == "Sintra"


def test_sin_red_no_hay_nombre_y_se_dice_por_que():
    ciudad, zona, error = nombre_del_punto(41.9, 12.5, "es", nominatim_que_falla)
    assert (ciudad, zona) == (None, None)
    assert error == "Nominatim falló, OSError: sin conexión"


def test_sin_ciudad_dice_el_pais_sin_zona():
    # Lo que dio Nominatim en Colab para el punto de Trevi, que cayó en el Vaticano.
    pedir = lambda lat, lon, idioma: {"address": {"suburb": "Municipio Roma I", "country": "Ciudad del Vaticano"}}
    assert nombre_del_punto(41.9037, 12.4575, "es", pedir) == ("Ciudad del Vaticano", None, None)
    assert frase_del_sitio("Ciudad del Vaticano", None, "es") == "Estás en Ciudad del Vaticano."


def test_sin_ciudad_ni_pais_no_hay_nombre():
    pedir = lambda lat, lon, idioma: {"address": {"suburb": "Alfama"}}
    assert nombre_del_punto(0, 0, "es", pedir) == (None, None, "Nominatim no dio ninguna ciudad ni país")


def test_la_consulta_va_en_el_idioma_del_perfil_y_con_agente():
    url = URL_NOMBRE.format(lat=41.9, lon=12.5, idioma="en")
    assert "accept-language=en" in url and "zoom=14" in url
    assert AGENTE and "@" not in AGENTE


@pytest.mark.parametrize("ciudad, zona, idioma, frase", [
    ("Roma", "Pigna", "es", "Estás en Roma, cerca de Pigna."),
    ("Rome", "Pigna", "en", "You're in Rome, near Pigna."),
    ("Madrid", None, "es", "Estás en Madrid."),
    ("Lisboa", "Lisboa", "es", "Estás en Lisboa."),
    (None, None, "es", "Estás aquí."),
    (None, None, "en", "You're here."),
])
def test_criterios_2_y_3_la_frase_del_sitio(ciudad, zona, idioma, frase):
    assert frase_del_sitio(ciudad, zona, idioma) == frase


def test_criterio_4_la_duda_no_nombra_ningun_sitio():
    for idioma in ("es", "en"):
        duda_ = FRASES_DONDE[idioma]["duda"]
        assert "{" not in duda_
        assert "foto" in duda_ or "photo" in duda_


def test_criterio_6_el_codigo_no_tiene_nombres_de_sitios():
    codigo = Path(donde.__file__).read_text(encoding="utf-8")
    sitios = ["Roma", "Rome", "Madrid", "Lisboa", "Lisbon", "Panteón", "Pantheon", "Trevi", "Sol",
              "Alfama", "Trastevere", "Pigna", "Italia", "Italy", "España", "Spain", "Portugal"]
    assert [s for s in sitios if re.search(rf"\b{s}\b", codigo)] == []


def test_los_modelos_de_verdad_no_hacen_falta_para_importar():
    assert "geoclip" not in sys.modules and "staticmap" not in sys.modules


class Tensor(list):
    def tolist(self):
        return list(self)


def test_puntos_de_geoclip_con_un_modelo_de_mentira(monkeypatch):
    llamadas = []

    class GeoCLIP:
        def to(self, dispositivo):
            llamadas.append(dispositivo)
            return self

        def predict(self, foto, top_k):
            llamadas.append((foto, top_k))
            return Tensor([[41.9, 12.48], [41.8, 12.5], [41.7, 12.4]]), Tensor([0.012, 0.008, 0.006])

    torch = SimpleNamespace(cuda=SimpleNamespace(is_available=lambda: False))
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(sys.modules, "geoclip", SimpleNamespace(GeoCLIP=GeoCLIP))
    monkeypatch.setattr(donde, "_geoclip", None)
    assert puntos_geoclip("panteon.jpg") == [(41.9, 12.48, 0.012), (41.8, 12.5, 0.008), (41.7, 12.4, 0.006)]
    assert llamadas == ["cpu", ("panteon.jpg", 3)]


def test_el_mapa_pone_los_3_puntos_y_el_primero_encima_en_rojo(monkeypatch, tmp_path):
    marcas, guardado = [], []

    class StaticMap:
        def __init__(self, ancho, alto, **opciones):
            assert opciones["headers"] == {"User-Agent": AGENTE}

        def add_marker(self, marca):
            marcas.append(marca)

        def render(self):
            return SimpleNamespace(save=guardado.append)

    staticmap = SimpleNamespace(StaticMap=StaticMap, CircleMarker=lambda *a: a)
    monkeypatch.setitem(sys.modules, "staticmap", staticmap)
    salida = str(tmp_path / "mapa.png")
    puntos = [(41.9, 12.48, 0.012), (41.8, 12.5, 0.008), (41.7, 12.4, 0.006)]
    assert pintar_mapa(puntos, salida) == salida
    assert guardado == [salida]
    # staticmap quiere (lon, lat). El primero se pinta el último, para que quede encima.
    assert marcas[-1] == ((12.48, 41.9), "#d22828", 18)
    assert [m[0] for m in marcas[:2]] == [(12.4, 41.7), (12.5, 41.8)]
