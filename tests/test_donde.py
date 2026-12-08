"""¿Dónde estoy?, con puntos, servicios y modelos de mentira, sin red ni GPU."""

import re
from pathlib import Path

import pytest

from unlost import donde
from unlost.donde import AGENTE, FRASES_DONDE, UMBRAL_DUDA_KM, URL_NOMBRE, distancia_km, duda, frase_del_sitio, nombre_del_punto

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


def test_sin_ciudad_en_la_respuesta_no_hay_nombre():
    assert nombre_del_punto(0, 0, "es", nominatim({"suburb": "Alfama"})) == (None, None, "Nominatim no dio ninguna ciudad")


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
