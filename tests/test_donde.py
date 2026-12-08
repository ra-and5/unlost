"""¿Dónde estoy?, con puntos, servicios y modelos de mentira, sin red ni GPU."""

import pytest

from unlost.donde import UMBRAL_DUDA_KM, distancia_km, duda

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
