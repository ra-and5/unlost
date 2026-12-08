"""OWLv2 sin el modelo: las cuentas de las cajas y de la mejor coincidencia."""

import sys

from unlost.owl import MODELO_OWL, caja_en_pixeles, mejor_caja


def test_la_caja_pasa_de_centro_y_tamano_a_esquinas_en_pixeles():
    assert caja_en_pixeles((0.5, 0.5, 0.2, 0.4), 1000) == (400, 300, 600, 700)


def test_en_una_foto_apaisada_cuenta_el_lado_mayor():
    assert caja_en_pixeles((0.25, 0.25, 0.1, 0.1), 1200) == (240, 240, 360, 360)


def test_buscar_se_queda_con_la_caja_que_mas_se_parece():
    puntuaciones = [0.02, 0.81, 0.10]
    cajas = [(0.1, 0.1, 0.1, 0.1), (0.5, 0.5, 0.2, 0.2), (0.9, 0.9, 0.1, 0.1)]
    assert mejor_caja(puntuaciones, cajas, 100) == (0.81, (40, 40, 60, 60))


def test_la_puntuacion_no_se_reescala():
    assert mejor_caja([0.03, 0.05], [(0.5, 0.5, 0.1, 0.1), (0.2, 0.2, 0.1, 0.1)], 100)[0] == 0.05


def test_es_owlv2():
    assert MODELO_OWL == "google/owlv2-base-patch16-ensemble"


def test_los_modelos_de_verdad_no_hacen_falta_para_importar():
    assert "transformers" not in sys.modules and "torch" not in sys.modules
