"""Las frases claras de la carta, leídas con la tabla, sin LLM."""

import pytest

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.frases_carta import (
    aplicar_leyenda,
    es_de_la_leyenda,
    leyenda_de_alergenos,
    numeros_de_alergenos,
    sin_listas_de_alergenos,
    idioma_de_las_frases,
    leer_frases,
    leer_notas,
    lo_que_dice,
    lo_que_dice_la_nota,
    sin_acentos,
)
from unlost.lectura_carta import Linea
from unlost.perfil import PERFILES_DEMO, Perfil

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


def lineas(*textos, alto=20):
    """Líneas una debajo de otra, como las daría el OCR."""
    return [Linea(t, (10, i * alto, 210, i * alto + alto - 2), 0.95) for i, t in enumerate(textos)]


# La leyenda numerada de alérgenos, con líneas sacadas de las cartas reales de la demo.

VOGLIA_DI_PIZZA = [
    "Allergeni",
    "(1) glutine (2) crostacei (3) uova (4) pesce (5) arachidi (6) soia",
    "(7) latte (8) frutta guscio (9) sedano (10) senape",
    "(11) semi di sesamo (12) anidride solforosa (13) lupini (14) molluschi",
]
RIONE_13 = [
    "Allergeni",
    "sensi del Reg. Ue 1169/11, evidenziate nel menù con la",
    "1. Cereali contenenti glutine come grano, segale, orzo",
    "(incluso lattosio); 8. Frutta a guscio come mandorle,",
]


def test_leyenda_de_voglia_di_pizza():
    assert leyenda_de_alergenos(lineas(*VOGLIA_DI_PIZZA), LUCIA) == {"gluten": (1, "(1) glutine")}
    assert leyenda_de_alergenos(lineas(*VOGLIA_DI_PIZZA), TOM) == {"frutos secos": (8, "(8) frutta guscio")}


def test_leyenda_de_rione_13():
    assert leyenda_de_alergenos(lineas(*RIONE_13), LUCIA) == {"gluten": (1, "1. Cereali contenenti glutine")}
    assert leyenda_de_alergenos(lineas(*RIONE_13), TOM) == {"frutos secos": (8, "8. Frutta a guscio")}


def test_leyenda_en_ingles_y_peanuts_no_son_nuts():
    ingles = lineas("Allergens", "(5) peanuts (6) soy", "(1) gluten (8) nuts")
    assert leyenda_de_alergenos(ingles, TOM) == {"frutos secos": (8, "(8) nuts")}
    solo_cacahuetes = lineas("Allergens", "(5) peanuts (6) soy")
    assert leyenda_de_alergenos(solo_cacahuetes, TOM) == {}


def test_sin_cabecera_de_alergenos_no_hay_leyenda():
    # «1. Glutine free pizza» sería el nombre de un plato, no una leyenda.
    assert leyenda_de_alergenos(lineas("Pizze", "1. Glutine free pizza 9 €"), LUCIA) == {}


def test_un_numero_fuera_del_reglamento_no_cuenta():
    assert leyenda_de_alergenos(lineas("Allergeni", "(21) glutine"), LUCIA) == {}


def test_una_alergia_sin_palabras_de_leyenda_no_se_busca():
    marisco = Perfil("es", "EUR", ["marisco"], None, 20.0, "Roma", 3, "cabina")
    assert leyenda_de_alergenos(lineas(*VOGLIA_DI_PIZZA), marisco) == {}


@pytest.mark.parametrize("texto, esperado", [
    ("Polpette al pomodoro della Nonna (1, 3, 7) 15", ({1, 3, 7}, "(1, 3, 7)")),
    ("Tiramisù - 3, 7", ({3, 7}, "- 3, 7")),
    ("1 - Mais, Tonno (sweet corn, tuna fish) - 4", ({4}, "- 4")),
    ("Margherita storica (1) 8", ({1}, "(1)")),
    ("Caramelle di scamorza (4pz) (7) 8", ({7}, "(7)")),
    ("Suppli con ragù (1pz) 3", None),
    ("Pane (bread) € 3,00", None),
    ("Dolci - 7,00", None),
    ("Lattuga, Rucola €14,50", None),
    ("Tagliere (1, 7) per 2 persone (21)", ({1, 7}, "(1, 7)")),
])
def test_numeros_de_alergenos_del_plato(texto, esperado):
    assert numeros_de_alergenos(texto) == esperado


def test_varias_listas_en_un_plato_se_juntan():
    assert numeros_de_alergenos("Pizza (1, 7) con pistacchi - 8") == ({1, 7, 8}, "(1, 7) - 8")


LEYENDA_GLUTEN = {"gluten": (1, "(1) glutine")}
LEYENDA_NUECES = {"frutos secos": (8, "8. Frutta a guscio")}


def test_criterio_1_sin_el_numero_la_carta_dice_que_no_lo_lleva():
    plato = Plato("Tiramisù", texto="Tiramisù - 3, 7")
    aplicar_leyenda([plato], LEYENDA_GLUTEN)
    assert plato.dice == {"gluten": APTO}
    assert plato.citas == {"gluten": "- 3, 7 · (1) glutine"}


def test_criterio_2_con_el_numero_la_carta_dice_que_lo_lleva():
    from unlost.carta import ROJO, color_del_plato

    plato = Plato("La gialla", texto="La gialla: datterini, pistacchi (1, 7, 8) 11", precio=11)
    aplicar_leyenda([plato], LEYENDA_NUECES)
    assert plato.dice == {"frutos secos": NO_APTO}
    assert color_del_plato(plato, TOM, None) == (ROJO, "rojo: la carta dice que lleva frutos secos")


def test_criterio_3_sin_leyenda_sigue_sin_decir_nada():
    plato = Plato("Gnocchi", texto="Gnocchi con pomodoro (1, 7) 15", dice={"gluten": NO_DICE})
    aplicar_leyenda([plato], {})
    assert plato.dice == {"gluten": NO_DICE}


def test_criterio_4_un_plato_sin_numeros_sigue_sin_decir_nada():
    plato = Plato("Frutta del giorno", texto="Frutta del giorno 6", dice={"gluten": NO_DICE})
    aplicar_leyenda([plato], LEYENDA_GLUTEN)
    assert plato.dice == {"gluten": NO_DICE}
    assert plato.citas == {}


def test_criterio_5_lo_que_lleva_gana_a_lo_que_no_lleva():
    # El LLM citó «pistacchi» como que lleva frutos secos, y la lista no tiene el 8.
    plato = Plato("Gelato", texto="Gelato ai pistacchi (3, 7) 6", dice={"frutos secos": NO_APTO},
                  citas={"frutos secos": "pistacchi"})
    aplicar_leyenda([plato], LEYENDA_NUECES)
    assert plato.dice == {"frutos secos": NO_APTO}
    assert plato.citas == {"frutos secos": "pistacchi"}


def test_la_leyenda_que_dice_que_lo_lleva_gana_al_llm():
    plato = Plato("Pizza", texto="Pizza senza glutine (1, 7) 9", dice={"gluten": APTO},
                  citas={"gluten": "senza glutine"})
    aplicar_leyenda([plato], LEYENDA_GLUTEN)
    assert plato.dice == {"gluten": NO_APTO}
    assert plato.citas == {"gluten": "(1, 7) · (1) glutine"}


def test_lo_que_ya_decia_que_no_lo_lleva_se_queda_con_su_cita():
    plato = Plato("Risotto", texto="Risotto senza glutine (7) 14", dice={"gluten": APTO},
                  citas={"gluten": "senza glutine"})
    aplicar_leyenda([plato], LEYENDA_GLUTEN)
    assert plato.citas == {"gluten": "senza glutine"}


@pytest.mark.parametrize("texto", VOGLIA_DI_PIZZA + RIONE_13[:2] + ["(1) gluten (2) crustaceans (3) eggs"])
def test_las_lineas_de_la_leyenda_no_son_de_platos(texto):
    assert es_de_la_leyenda(texto)


@pytest.mark.parametrize("texto", [
    "1. Carciofi alla giudia  9,00 €",
    "Pizza 4 formaggi (1) con 2 uova 9",
    "Rigatone alla carbonara (1, 3, 7, 10, 12) 13",
    "10 - Mais, Uovo, Carote, Burrata - 3, 7",
])
def test_las_lineas_de_platos_no_son_de_la_leyenda(texto):
    assert not es_de_la_leyenda(texto)


def test_el_texto_sin_sus_listas_de_alergenos():
    assert sin_listas_de_alergenos("Tiramisù - 3, 7") == "Tiramisù"
    assert sin_listas_de_alergenos("Caramelle di scamorza (4pz) (7) 8") == "Caramelle di scamorza (4pz) 8"
