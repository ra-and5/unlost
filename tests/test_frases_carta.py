"""Las frases claras de la carta, leídas con la tabla, sin LLM."""

import pytest

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.frases_carta import (
    idioma_de_las_frases,
    leer_frases,
    leer_notas,
    lo_que_dice,
    lo_que_dice_la_nota,
    sin_acentos,
)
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


# La nota del pie de la carta preparada, tal cual la leyó EasyOCR.
NOTA_OCR = "Nessun piatto contiene frutta a guscio, tranne il n _ 7 ."


def platos_numerados(*textos):
    return [Plato(f"Plato {i}", texto=t) for i, t in enumerate(textos, start=1)]


def test_criterio_3_nota_general_con_excepcion():
    platos = platos_numerados("1. Carciofi senza glutine", "2. Tonnarelli", "7 Tiramisù al pistacchio")
    leer_frases(platos, TOM)
    leer_notas(platos, [NOTA_OCR], TOM)
    assert [p.dice["frutos secos"] for p in platos] == [APTO, APTO, NO_APTO]
    assert platos[0].citas["frutos secos"] == NOTA_OCR
    assert platos[2].citas["frutos secos"] == "pistacchio"


def test_el_plato_excluido_que_no_dice_nada_se_queda_sin_decir():
    platos = platos_numerados("1. Carciofi", "7 Tiramisù")
    leer_frases(platos, TOM)
    leer_notas(platos, ["Nessun piatto contiene frutta a guscio, tranne il n. 7"], TOM)
    assert [p.dice["frutos secos"] for p in platos] == [APTO, NO_DICE]


def test_la_nota_tal_cual_la_leyo_el_ocr():
    assert lo_que_dice_la_nota(NOTA_OCR, "frutos secos") == (APTO, {7})
    assert lo_que_dice_la_nota(NOTA_OCR, "gluten") == (NO_DICE, None)


def test_una_excepcion_sin_numeros_no_se_usa():
    assert lo_que_dice_la_nota("Nessun piatto contiene frutta a guscio, tranne i dolci", "frutos secos") == (NO_DICE, None)


def test_con_excepcion_un_plato_sin_numero_no_se_toca():
    plato = Plato("Gricia", texto="Gricia 13")
    leer_frases([plato], TOM)
    leer_notas([plato], [NOTA_OCR], TOM)
    assert plato.dice["frutos secos"] == NO_DICE


def test_tutti_i_piatti_sono_senza_glutine():
    platos = [Plato("Gricia", texto="Gricia 13"), Plato("Pizza", texto="Pizza con glutine 8")]
    leer_frases(platos, LUCIA)
    leer_notas(platos, ["Tutti i piatti sono senza glutine"], LUCIA)
    # Lo que dice el plato gana a la nota.
    assert [p.dice["gluten"] for p in platos] == [APTO, NO_APTO]
    assert platos[0].citas["gluten"] == "Tutti i piatti sono senza glutine"


def test_una_nota_que_no_habla_de_todos_no_vale_para_todos():
    assert lo_que_dice_la_nota("Pane senza glutine su richiesta", "gluten") == (NO_DICE, None)
    assert lo_que_dice_la_nota("All dishes are gluten free", "gluten") == (APTO, None)


def test_criterio_8_lo_que_la_carta_no_dice_no_se_adivina():
    # Todo el mundo sabe que las tagliatelle llevan gluten, pero la carta no lo dice.
    assert lo_que_dice("3. Tagliatelle ai funghi 14,00 € vegetariano", "gluten") == (NO_DICE, "")
