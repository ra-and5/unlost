"""Las frases claras de la carta, leídas con la tabla, sin LLM."""

import pytest

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.frases_carta import idioma_de_las_frases, leer_frases, lo_que_dice, sin_acentos
from unlost.perfil import PERFILES_DEMO

LUCIA = PERFILES_DEMO["lucia"]  # gluten y vegetariana
TOM = PERFILES_DEMO["tom"]      # frutos secos


def test_criterio_1_frases_de_apto_sin_preguntar_al_llm():
    plato = Plato("Tonnarelli", texto="2. Tonnarelli cacio e pepe 12,00 € pasta senza glutine vegetariano")
    leer_frases([plato], LUCIA)
    assert plato.dice == {"gluten": APTO, "vegetariana": APTO}
    assert plato.citas == {"gluten": "senza glutine", "vegetariana": "vegetariano"}


def test_criterio_2_frase_de_no_apto():
    plato = Plato("Abbacchio", texto="6. Abbacchio alla romana 32,00 € senza glutine carne d'agnello")
    leer_frases([plato], LUCIA)
    assert plato.dice == {"gluten": APTO, "vegetariana": NO_APTO}
    assert plato.citas["vegetariana"] == "Abbacchio"  # la primera palabra de carne que nombra


def test_criterio_4_lo_que_niega_no_cuenta():
    assert lo_que_dice("Lasagna senza carne", "vegetariana") == (NO_DICE, "")
    assert lo_que_dice("Torta sin frutos secos", "frutos secos") == (APTO, "sin frutos secos")


def test_pasta_senza_glutine_no_es_gluten():
    assert lo_que_dice("pasta senza glutine", "gluten") == (APTO, "senza glutine")


def test_lo_que_lleva_gana():
    assert lo_que_dice("vegetariano, con guanciale", "vegetariana") == (NO_APTO, "guanciale")
    assert lo_que_dice("contiene glutine e frutta a guscio", "gluten") == (NO_APTO, "glutine")
    assert lo_que_dice("contiene glutine e frutta a guscio", "frutos secos") == (NO_APTO, "frutta a guscio")


def test_nombrar_el_fruto_es_decir_que_lo_lleva():
    assert lo_que_dice("Tiramisù al pistacchio 7 €", "frutos secos") == (NO_APTO, "pistacchio")
    # «peanuts» no son «nuts» (los cacahuetes son otra alergia).
    assert lo_que_dice("Satay with peanuts", "frutos secos") == (NO_DICE, "")


@pytest.mark.parametrize("texto, restriccion, esperado", [
    ("Risotto senza glutine", "gluten", (APTO, "senza glutine")),
    ("Arroz sin gluten", "gluten", (APTO, "sin gluten")),
    ("Gluten-free pancakes", "gluten", (APTO, "Gluten-free")),
    ("Galette sans gluten", "gluten", (APTO, "sans gluten")),
    ("Glutenfreie Nudeln, glutenfrei", "gluten", (APTO, "glutenfrei")),
    ("Bolo sem glúten", "gluten", (APTO, "sem glúten")),
    ("Bolo sem gluten", "gluten", (APTO, "sem gluten")),  # el OCR se come la tilde
    ("Contiene gluten", "gluten", (NO_APTO, "gluten")),
    ("Brownie with walnuts", "frutos secos", (NO_APTO, "walnuts")),
    ("Tarte aux amandes", "frutos secos", (NO_APTO, "amandes")),
    ("Kuchen mit Haselnüsse", "frutos secos", (NO_APTO, "Haselnüsse")),
    ("Bacalhau à Brás", "vegetariana", (NO_APTO, "Bacalhau")),
    ("Gemüsecurry, vegetarisch", "vegetariana", (APTO, "vegetarisch")),
    ("Quiche végétarienne", "vegetariana", (APTO, "végétarienne")),
    ("Croque monsieur au jambon", "vegetariana", (NO_APTO, "jambon")),
    ("Baccala fritto", "vegetariana", (NO_APTO, "Baccala")),
])
def test_una_frase_en_cada_idioma(texto, restriccion, esperado):
    assert lo_que_dice(texto, restriccion) == esperado


def test_una_restriccion_sin_fila_no_dice_nada():
    assert lo_que_dice("Paella de marisco", "marisco") == (NO_DICE, "")


def test_sin_acentos_no_mueve_las_posiciones():
    for texto in ("Tiramisù", "Straße", "İstanbul kebap", "bœuf"):
        assert len(sin_acentos(texto)) == len(texto)
    assert sin_acentos("Baccalà SENZA Glutine") == "baccala senza glutine"


def test_el_idioma_de_la_carta_preparada():
    textos = ["1. Carciof alla giudia 9,00 € senza glutine vegetariano",
              "4. Bucatini all'amatriciana 13,00 € contiene glutine con guanciale (carne)"]
    assert idioma_de_las_frases(textos) == "it"


def test_el_idioma_sin_frases_propias_no_se_sabe():
    assert idioma_de_las_frases(["Tagliatelle vegetariano"]) is None  # italiano, español o portugués
    assert idioma_de_las_frases(["Fish and chips"]) == "en"
    assert idioma_de_las_frases(["Menu del giorno"]) is None
