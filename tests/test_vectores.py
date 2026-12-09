"""CLIP y DINOv2 sin los modelos: las cuentas con los vectores."""

import sys

from unlost.vectores import MODELO_CLIP, MODELO_DINO, mas_parecido, normalizar, parecido


def test_normalizar_deja_el_vector_con_longitud_1():
    assert normalizar([3.0, 4.0]) == [0.6, 0.8]


def test_un_vector_se_parece_del_todo_a_si_mismo():
    assert parecido([0.6, 0.8], [0.6, 0.8]) == 1.0


def test_dos_vectores_perpendiculares_no_se_parecen_nada():
    assert parecido([1.0, 0.0], [0.0, 1.0]) == 0.0


def test_mas_parecido_da_la_posicion_y_el_parecido_del_mejor():
    candidatos = [[1.0, 0.0], [0.6, 0.8], [0.0, 1.0]]
    assert mas_parecido([0.0, 1.0], candidatos) == (2, 1.0)


def test_mas_parecido_sin_candidatos():
    assert mas_parecido([1.0, 0.0], []) == (None, 0.0)


def test_son_clip_y_dinov2():
    assert MODELO_CLIP == "openai/clip-vit-base-patch32"
    assert MODELO_DINO == "facebook/dinov2-small"


def test_los_modelos_de_verdad_no_hacen_falta_para_importar():
    assert "transformers" not in sys.modules and "torch" not in sys.modules
