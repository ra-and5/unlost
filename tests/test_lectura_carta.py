"""Leer la carta con líneas de OCR de mentira, sin EasyOCR ni LLM."""

import pytest

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.lectura_carta import (
    Linea,
    agrupar_platos,
    aplicar_leyenda,
    en_renglones,
    es_de_la_leyenda,
    json_de,
    leer_lo_que_dice,
    leyenda_de_alergenos,
    lineas_de_easyocr,
    moneda_de_la_carta,
    notas_generales,
    numeros_de_alergenos,
    por_que_no_vale,
    precio_de,
    sin_listas_de_alergenos,
)
from unlost.perfil import PERFILES_DEMO, Perfil

from datos_ocr import OCR_CARTA_PREPARADA


def lineas(*textos, x=10, alto=20):
    """Líneas una debajo de otra, como las daría el OCR, con confianza alta."""
    return [Linea(t, (x, i * alto, x + 200, i * alto + alto - 2), 0.95) for i, t in enumerate(textos)]


@pytest.mark.parametrize("texto, esperado", [
    ("Cacio e pepe 12", (12.0, None)),
    ("Cacio e pepe 12,50 €", (12.5, "EUR")),
    ("Fish and chips £9.5", (9.5, "GBP")),
    ("€ 8", (8.0, "EUR")),
    ("16,00 euro", (16.0, "EUR")),
    ("Amatriciana 15,50 Euro", (15.5, "EUR")),
    ("Pizza 4 formaggi", None),
    ("Primi piatti", None),
    ("3. Carbonara", None),
])
def test_precio_al_final_de_la_linea(texto, esperado):
    assert precio_de(texto) == esperado


def test_moneda_de_la_carta_la_que_mas_sale():
    assert moneda_de_la_carta(lineas("Primi", "Cacio 12 €", "Gricia 13 €", "Acqua 2")) == "EUR"
    assert moneda_de_la_carta(lineas("Cacio 12", "Gricia 13")) is None


NUMERADA = lineas(
    "Primi piatti",
    "1. Cacio e pepe",
    "pecorino e pepe nero 12 €",
    "2. Carbonara",
    "guanciale, uovo 13 €",
    "3. Tagliatelle ai funghi",
    "11 €",
)


def test_e_por_numeros_cada_plato_de_su_numero_al_siguiente():
    platos, metodo = agrupar_platos(NUMERADA, agrupar=lambda t: pytest.fail("con números no hace falta el LLM"))
    assert metodo == "E"
    assert [p.nombre for p in platos] == ["Cacio e pepe", "Carbonara", "Tagliatelle ai funghi"]
    assert [p.precio for p in platos] == [12.0, 13.0, 11.0]
    assert platos[0].texto == "1. Cacio e pepe pecorino e pepe nero 12 €"
    # La caja une las de sus dos líneas.
    assert platos[0].caja == (10, 20, 210, 58)


SIN_NUMEROS = lineas(
    "Primi piatti",          # 0, título
    "Cacio e pepe",          # 1
    "pecorino 12 €",         # 2
    "Carbonara 13 €",        # 3
    "Tagliatelle ai funghi", # 4
    "11 €",                  # 5
)


def test_a_con_el_llm_cuando_no_hay_numeros():
    platos, metodo = agrupar_platos(SIN_NUMEROS, agrupar=lambda textos: [[1, 2], [3], [4, 5]])
    assert metodo == "A"
    assert [(p.nombre, p.precio) for p in platos] == [("Cacio e pepe", 12.0), ("Carbonara", 13.0), ("Tagliatelle ai funghi", 11.0)]


@pytest.mark.parametrize("respuesta", [
    [[1, 2], [3]],            # deja fuera la línea 5, que tiene precio
    [[1, 2], [2, 3], [4, 5]], # repite la línea 2
    [[1, 2], [3], [4, 9]],    # la línea 9 no existe
    "no es una lista",
    [[1, 2], [], [3, 4, 5]],  # un plato vacío
])
def test_si_la_respuesta_del_llm_no_vale_pasa_a_b(respuesta):
    platos, metodo = agrupar_platos(SIN_NUMEROS, agrupar=lambda textos: respuesta)
    assert metodo == "B"


def test_si_el_llm_falla_pasa_a_b():
    def roto(textos):
        raise ValueError("JSON no válido")

    assert agrupar_platos(SIN_NUMEROS, agrupar=roto)[1] == "B"


def test_b_por_posicion_cada_plato_acaba_en_su_precio():
    platos, metodo = agrupar_platos(SIN_NUMEROS)
    assert metodo == "B"
    # El título se queda pegado al primer plato. Por eso B es solo la reserva.
    assert [p.precio for p in platos] == [12.0, 13.0, 11.0]
    assert platos[2].nombre == "Tagliatelle ai funghi"


def test_el_llm_recibe_las_lineas_en_orden_de_lectura():
    desordenadas = list(reversed(SIN_NUMEROS))
    recibidas = []
    agrupar_platos(desordenadas, agrupar=lambda textos: recibidas.append(textos) or [[1, 2], [3], [4, 5]])
    assert recibidas[0][0] == "Primi piatti"


def test_numeros_que_no_van_en_orden_no_cuentan_como_carta_numerada():
    revueltas = lineas("3. Cacio 12", "1. Carbonara 13", "2. Gricia 11")
    assert agrupar_platos(revueltas)[1] == "B"


LUCIA = PERFILES_DEMO["lucia"]


def llm_que_dice(idioma, *por_plato):
    def extraer(textos, buscadas, notas=()):
        extraer.preguntado = (textos, buscadas)
        extraer.notas = list(notas)
        return {"idioma": idioma, "platos": list(por_plato)}
    return extraer


def apto(cita):
    return {"dice": APTO, "cita": cita}


def test_una_cita_que_esta_en_el_plato_cuenta():
    plato = Plato("Cacio e pepe", texto="Cacio e pepe (senza glutine, vegetariano) 12 €")
    extraer = llm_que_dice("it", {"gluten": apto("senza glutine"), "vegetariana": apto("vegetariano")})
    assert leer_lo_que_dice([plato], [], LUCIA, extraer) == "it"
    assert plato.dice == {"gluten": APTO, "vegetariana": APTO}
    assert plato.citas == {"gluten": "senza glutine", "vegetariana": "vegetariano"}
    assert extraer.preguntado == ([plato.texto], ["gluten", "vegetariana"])


def test_criterio_8_lo_que_el_llm_sabe_sin_citar_la_carta_no_cuenta():
    # El LLM «sabe» que las tagliatelle llevan gluten, pero la carta no lo dice.
    plato = Plato("Tagliatelle ai funghi", texto="Tagliatelle ai funghi 11 €")
    extraer = llm_que_dice("it", {"gluten": {"dice": NO_APTO, "cita": "pasta all'uovo con glutine"}})
    leer_lo_que_dice([plato], [], LUCIA, extraer)
    assert plato.dice == {"gluten": NO_DICE, "vegetariana": NO_DICE}
    assert plato.citas == {}


def test_una_cita_de_otro_plato_no_vale():
    platos = [Plato("Cacio", texto="Cacio e pepe senza glutine 12"), Plato("Gricia", texto="Gricia 13")]
    extraer = llm_que_dice("it", {}, {"gluten": apto("senza glutine")})
    leer_lo_que_dice(platos, [], LUCIA, extraer)
    assert platos[1].dice["gluten"] == NO_DICE


def test_una_nota_general_de_la_carta_vale_para_todos():
    platos = [Plato("Gricia", texto="Gricia 13")]
    notas = ["Tutti i piatti sono senza glutine"]
    leer_lo_que_dice(platos, notas, LUCIA, llm_que_dice("it", {"gluten": apto("tutti i piatti sono senza glutine")}))
    assert platos[0].dice["gluten"] == APTO


def test_las_notas_son_las_lineas_que_no_son_de_ningun_plato():
    todas = lineas("Primi piatti", "Gricia 13", "Tutti i piatti sono senza glutine")
    platos = [Plato("Gricia", texto="Gricia 13")]
    assert notas_generales(todas, platos) == ["Primi piatti", "Tutti i piatti sono senza glutine"]


@pytest.mark.parametrize("dato", [
    {"dice": "sí", "cita": "senza glutine"},   # un valor que no es de los tres
    {"dice": APTO, "cita": ""},                # sin cita
    {"dice": APTO},                            # sin cita
    "apto",                                    # no es un diccionario
])
def test_lo_que_no_tiene_la_forma_esperada_es_no_dice(dato):
    plato = Plato("Cacio", texto="Cacio e pepe senza glutine 12")
    leer_lo_que_dice([plato], [], LUCIA, llm_que_dice("it", {"gluten": dato}))
    assert plato.dice["gluten"] == NO_DICE


def test_si_el_llm_falla_todo_es_no_dice_y_no_hay_idioma():
    def roto(textos, buscadas):
        raise RuntimeError("JSON no válido")

    plato = Plato("Cacio", texto="Cacio e pepe senza glutine 12")
    assert leer_lo_que_dice([plato], [], LUCIA, roto) is None
    assert plato.dice == {"gluten": NO_DICE, "vegetariana": NO_DICE}


def test_un_idioma_sin_plantilla_se_devuelve_igual():
    # La pregunta al camarero ya sale en inglés para los idiomas sin plantilla.
    assert leer_lo_que_dice([Plato("Bibimbap", texto="Bibimbap")], [], LUCIA, llm_que_dice("ko")) == "ko"
    assert leer_lo_que_dice([Plato("Bibimbap", texto="Bibimbap")], [], LUCIA, llm_que_dice("coreano")) is None


def test_criterio_9_un_cartel_del_metro_no_tiene_precios():
    metro = lineas("Linea A", "Direzione Battistini", "Uscita")
    assert por_que_no_vale(metro) == "el OCR no leyó ningún precio"


def test_criterio_9_una_foto_borrosa_lee_con_poca_confianza():
    borrosa = [Linea("Cac1o e pe?e 12", (0, 0, 100, 20), 0.2), Linea("Gr1c1a 13", (0, 20, 100, 40), 0.3)]
    assert por_que_no_vale(borrosa) == "el OCR leyó con confianza media 0.25, por debajo de 0.4"


def test_criterio_9_una_foto_sin_texto():
    assert por_que_no_vale([]) == "el OCR no leyó ningún texto"


def test_una_carta_legible_vale():
    assert por_que_no_vale(NUMERADA) is None


def test_lineas_de_easyocr_con_su_caja_y_su_confianza():
    resultado = [([[10, 5], [210, 7], [210, 30], [10, 28]], "Cacio e pepe 12 €", 0.91)]
    assert lineas_de_easyocr(resultado) == [Linea("Cacio e pepe 12 €", (10, 5, 210, 30), 0.91)]


@pytest.mark.parametrize("texto, esperado", [
    ("[[1, 2], [3]]", [[1, 2], [3]]),
    ('```json\n{"idioma": "it", "platos": []}\n```', {"idioma": "it", "platos": []}),
    ('Aquí lo tienes: {"Cacio e pepe": {"tipico": true}} Espero que ayude.', {"Cacio e pepe": {"tipico": True}}),
])
def test_json_de_la_respuesta_del_llm(texto, esperado):
    assert json_de(texto) == esperado


@pytest.mark.parametrize("texto", ["No sé agrupar esta carta.", "[[1, 2], [3"])
def test_respuesta_sin_json_valido_lanza_error(texto):
    with pytest.raises(ValueError):
        json_de(texto)


def test_los_modelos_de_verdad_no_hacen_falta_para_importar():
    import sys
    assert "easyocr" not in sys.modules and "torch" not in sys.modules


# La leyenda numerada de alérgenos, con líneas sacadas de las cartas reales de la demo.

TOM = PERFILES_DEMO["tom"]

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


def test_el_nombre_del_plato_va_sin_sus_numeros_de_alergenos():
    assert sin_listas_de_alergenos("Tiramisù - 3, 7") == "Tiramisù"
    assert sin_listas_de_alergenos("Caramelle di scamorza (4pz) (7) 8") == "Caramelle di scamorza (4pz) 8"
    platos, _ = agrupar_platos(lineas("1. Tiramisù - 3, 7  7 €", "2. Polpette (1, 3, 7)  15 €", "3. Frutta  5 €"))
    assert [p.nombre for p in platos] == ["Tiramisù", "Polpette", "Frutta"]




def test_trozos_cercanos_del_mismo_renglon_se_juntan_y_el_precio_no():
    juntas = [l.texto for l in en_renglones(OCR_CARTA_PREPARADA)]
    assert "2. Tonnarelli cacio e pepe" in juntas
    assert "1. Carciofi alla giudia" in juntas
    assert "senza glutine vegetariano" in juntas
    assert "12,00 €" in juntas


def test_la_caja_y_la_confianza_de_lo_que_se_junta():
    (junta,) = en_renglones([Linea("7", (110, 1434, 140, 1470), 1.0), Linea("Tiramisù", (152, 1422, 342, 1478), 0.5)])
    assert junta.caja == (110, 1422, 342, 1478)
    assert junta.confianza == pytest.approx((1.0 * 1 + 0.5 * 8) / 9)


def test_otra_columna_no_se_junta():
    izquierda, derecha = Linea("Gricia 13", (10, 0, 200, 30), 0.9), Linea("Diavola 11", (600, 2, 800, 32), 0.9)
    assert en_renglones([derecha, izquierda]) == [izquierda, derecha]


def test_carta_preparada_cada_plato_con_su_precio_y_sin_las_notas():
    platos, metodo = agrupar_platos(en_renglones(OCR_CARTA_PREPARADA))
    assert metodo == "E"
    assert [(p.nombre, p.precio) for p in platos] == [
        ("Carciofi alla giudia", 9.0),
        ("Tonnarelli cacio e pepe", 12.0),
        ("Tagliatelle ai funghi", 14.0),
        ("Bucatini all'amatriciana", 13.0),
        ("Risotto ai carciofi", 18.0),
        ("Abbacchio alla romana", 32.0),
        ("Tiramisù al pistacchio", 7.0),
    ]
    # El OCR lee «7 . Tiramisù», con un espacio antes del punto, y sigue siendo el plato 7.
    assert platos[6].texto == "7 . Tiramisù al pistacchio 7,00 € contiene glutine e frutta a guscio"


def test_los_titulos_y_la_nota_del_pie_quedan_como_notas_generales():
    lineas_ = en_renglones(OCR_CARTA_PREPARADA)
    platos, _ = agrupar_platos(lineas_)
    notas = notas_generales(lineas_, platos)
    assert "DOLCI" in notas
    assert "Nessun piatto contiene frutta a guscio, tranne il n 7 ." in notas


# Qwen solo para lo que la tabla de frases no aclara (cambio f1-frases-carta).

def test_criterio_5_una_cita_que_no_nombra_la_restriccion_no_vale():
    plato = Plato("Tagliatelle", texto="3. Tagliatelle ai funghi 14,00 € vegetariano", dice={"vegetariana": APTO},
                  citas={"vegetariana": "vegetariano"})
    extraer = llm_que_dice("it", {"gluten": {"dice": NO_APTO, "cita": "vegetariano"}})
    leer_lo_que_dice([plato], [], LUCIA, extraer)
    assert plato.dice == {"gluten": NO_DICE, "vegetariana": APTO}


def test_una_nota_que_habla_de_otra_cosa_no_vale_de_cita():
    plato = Plato("Carciofi", texto="1. Carciofi 9 €")
    extraer = llm_que_dice("it", {"vegetariana": {"dice": NO_APTO, "cita": "contiene frutta a guscio"}})
    leer_lo_que_dice([plato], ["Nessun piatto contiene frutta a guscio"], LUCIA, extraer)
    assert plato.dice["vegetariana"] == NO_DICE


def test_no_se_pregunta_por_un_plato_ya_en_rojo_ni_por_uno_ya_aclarado():
    rojo = Plato("Amatriciana", texto="Amatriciana con guanciale", dice={"gluten": NO_DICE, "vegetariana": NO_APTO})
    claro = Plato("Cacio", texto="Cacio senza glutine vegetariano", dice={"gluten": APTO, "vegetariana": APTO})
    dudoso = Plato("Gricia", texto="Gricia vegetariana 13", dice={"gluten": NO_DICE, "vegetariana": APTO})
    extraer = llm_que_dice("it", {"gluten": apto("senza glutine"), "vegetariana": {"dice": NO_APTO, "cita": "Gricia"}})
    leer_lo_que_dice([rojo, claro, dudoso], [], LUCIA, extraer)
    assert extraer.preguntado == (["Gricia vegetariana 13"], ["gluten", "vegetariana"])
    # Lo que ya decía la tabla no lo cambia el LLM, y su cita del gluten no está en el plato.
    assert dudoso.dice == {"gluten": NO_DICE, "vegetariana": APTO}


def test_si_la_tabla_lo_aclara_todo_no_se_pregunta_al_llm():
    claro = Plato("Cacio", texto="Cacio senza glutine vegetariano", dice={"gluten": APTO, "vegetariana": APTO})
    assert leer_lo_que_dice([claro], [], LUCIA, lambda t, b, n: pytest.fail("no hacía falta el LLM")) is None


def test_el_prompt_de_la_descripcion_prohibe_los_ingredientes(monkeypatch):
    import unlost.lectura_carta as lectura

    preguntado = {}
    monkeypatch.setattr(lectura, "preguntar_al_llm", lambda instrucciones, contenido: preguntado.update(i=instrucciones))
    lectura.describir_con_qwen(["Tonnarelli cacio e pepe"], "Roma", "es")
    assert "No nombres ningún ingrediente" in preguntado["i"]
    assert "un plato típico de pasta romana" in preguntado["i"]
    lectura.describir_con_qwen(["Tonnarelli cacio e pepe"], "Lisboa", "en")
    assert "a typical Roman pasta dish" in preguntado["i"]
    assert "un plato típico" not in preguntado["i"]


@pytest.mark.parametrize("texto", ["7. Tiramisù", "7 . Tiramisù", "7) Tiramisù", "7 ) Tiramisù", "7 Tiramisù"])
def test_el_numero_del_plato_con_o_sin_espacio_antes_del_punto(texto):
    platos, metodo = agrupar_platos(lineas("5. Risotto 18 €", "6. Abbacchio 32 €", texto + " 7 €"))
    assert metodo == "E"
    assert [p.nombre for p in platos] == ["Risotto", "Abbacchio", "Tiramisù"]


def test_a_qwen_se_le_pasan_las_notas_generales():
    # En la comparación de modelos de la 6.2, Tom sacaba 0 de 7 con los tres
    # Qwen. La nota del pie era lo único que decía que no hay frutos secos, y
    # no se le pasaba.
    plato = Plato("Carciofi", texto="1. Carciofi alla giudia 9 €")
    nota = "Nessun piatto contiene frutta a guscio, tranne il n 7 ."
    extraer = llm_que_dice("it", {"frutos secos": apto(nota)})
    leer_lo_que_dice([plato], [nota], TOM, extraer)
    assert extraer.notas == [nota]
    assert plato.dice["frutos secos"] == APTO


def test_el_prompt_de_qwen_lleva_las_notas(monkeypatch):
    import unlost.lectura_carta as lectura

    preguntado = {}
    monkeypatch.setattr(lectura, "preguntar_al_llm",
                        lambda instrucciones, contenido, maximo_tokens: preguntado.update(c=contenido))
    lectura.extraer_con_qwen(["1. Carciofi 9 €"], ["frutos secos"], ["Nessun piatto contiene frutta a guscio"])
    assert preguntado["c"] == "0: 1. Carciofi 9 €\nNotas generales de la carta:\nNessun piatto contiene frutta a guscio"


@pytest.mark.parametrize("texto", [
    "Focaccia /l,6,71",                 # tal cual los leyó el OCR en Rione 13 (6.2)
    "Ciambelline al vino {1,3,7,121",
    "Boscaiola: mozzarella, funghi 11,6,7",
    "Saltimbocca alla romana (1,7",
    "Marinaresca [1,4,6",
])
def test_una_lista_de_alergenos_mal_leida_no_es_un_precio(texto):
    assert precio_de(texto) is None


@pytest.mark.parametrize("texto, esperado", [
    ("Diavola: pomodoro, mozzarella (1,6,7) 11", (11.0, None)),
    ("Cacio e pepe 12,50 €", (12.5, "EUR")),
    ("Insalata greca (7) 12", (12.0, None)),
])
def test_el_precio_detras_de_una_lista_cerrada_si_vale(texto, esperado):
    assert precio_de(texto) == esperado
