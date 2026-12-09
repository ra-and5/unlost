"""OWLv2 sin el modelo: las cuentas de las cajas y la limpieza de las repetidas."""

import sys

from unlost.owl import MODELO_OWL, Deteccion, area, limpiar, solape


def test_el_area_de_una_caja():
    assert area((10, 20, 30, 60)) == 800


def test_dos_cajas_separadas_no_se_solapan():
    assert solape((0, 0, 10, 10), (20, 20, 30, 30)) == 0.0


def test_una_caja_dentro_de_otra_se_solapa_entera():
    # la cámara dentro del móvil
    assert solape((0, 0, 100, 200), (10, 10, 30, 40)) == 1.0


def test_limpiar_deja_una_caja_por_objeto_y_se_queda_con_la_mejor():
    detecciones = [
        Deteccion("a phone", 0.40, (0, 0, 100, 200)),
        Deteccion("a phone", 0.20, (10, 10, 30, 40)),
        Deteccion("a wallet", 0.30, (300, 300, 400, 380)),
    ]
    limpias = limpiar(detecciones, 1000, 1000)
    assert limpias == [detecciones[0], detecciones[2]]


def test_limpiar_quita_las_cajas_que_ocupan_media_bandeja():
    detecciones = [
        Deteccion("a belt", 0.60, (0, 0, 800, 600)),
        Deteccion("keys", 0.30, (100, 100, 150, 150)),
    ]
    assert limpiar(detecciones, 1000, 1000) == [detecciones[1]]


def test_es_owlv2():
    assert MODELO_OWL == "google/owlv2-base-patch16-ensemble"


def test_los_modelos_de_verdad_no_hacen_falta_para_importar():
    assert "transformers" not in sys.modules and "torch" not in sys.modules
