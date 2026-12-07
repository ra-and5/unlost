"""Las reglas de la carta con platos ya leídos, sin OCR ni LLM (Historia 2)."""

import pytest

from unlost.cambio import Cambio
from unlost.carta import (
    AMARILLO,
    APTO,
    GRIS,
    NO_APTO,
    NO_DICE,
    PREGUNTAS_CAMARERO,
    ROJO,
    VERDE,
    Plato,
    color_del_plato,
    pintar,
    preguntas_camarero,
    recomendacion,
)
from unlost.perfil import PERFILES_DEMO, Perfil

LUCIA = PERFILES_DEMO["lucia"]  # gluten, vegetariana, 15 € por plato
TOM = PERFILES_DEMO["tom"]      # frutos secos, sin dieta, 12 £ por plato (≈ 14,40 €)

EUROS = Cambio("EUR", "EUR", 1.0, "sin cambio", None)
A_LIBRAS = Cambio("EUR", "GBP", 0.83413, "web", "2026-12-04")


def plato(nombre, precio, **dice):
    # dice usa _ en vez de espacio («frutos_secos») para poder pasarlo como argumento.
    return Plato(nombre, precio=precio, dice={k.replace("_", " "): v for k, v in dice.items()})


def test_criterio_1_verde():
    p = plato("Cacio e pepe senza glutine", 12, gluten=APTO, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, EUROS) == (VERDE, "verde: puede comerlo y 12 € no pasa de 15 €")


def test_criterio_2_amarillo():
    p = plato("Risotto ai funghi senza glutine", 18, gluten=APTO, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, EUROS) == (AMARILLO, "amarillo: puede comerlo pero 18 € pasa de 15 €")


def test_criterio_3_rojo_por_gluten_cueste_lo_que_cueste():
    p = plato("Pizza margherita", 8, gluten=NO_APTO, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, EUROS) == (ROJO, "rojo: la carta dice que lleva gluten")


def test_criterio_3_rojo_por_carne():
    p = plato("Carbonara", 12, gluten=APTO, vegetariana=NO_APTO)
    assert color_del_plato(p, LUCIA, EUROS) == (ROJO, "rojo: la carta dice que no es vegetariana")


def test_criterio_4_gris_si_la_carta_no_dice_si_lleva_gluten():
    p = plato("Tagliatelle ai funghi", 11, gluten=NO_DICE, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, EUROS) == (GRIS, "gris: la carta no dice si lleva gluten")


def test_lo_que_la_carta_no_menciona_cuenta_como_no_dice():
    p = plato("Tagliatelle ai funghi", 11, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, EUROS)[0] == GRIS


def test_gris_con_las_dos_cosas_sin_aclarar():
    p = plato("Gnocchi", 10)
    assert color_del_plato(p, LUCIA, EUROS) == (GRIS, "gris: la carta no dice si lleva gluten ni si es vegetariana")


def test_rojo_va_antes_que_gris():
    p = plato("Saltimbocca", 16, gluten=NO_DICE, vegetariana=NO_APTO)
    assert color_del_plato(p, LUCIA, EUROS)[0] == ROJO


def test_criterio_5_tom_decide_con_el_precio_en_libras():
    # 15 € son 12,51 £, y pasa de sus 12 £. 14 € son 11,68 £ y no pasa.
    caro = plato("Bacalhau", 15, frutos_secos=APTO)
    barato = plato("Bacalhau", 14, frutos_secos=APTO)
    assert color_del_plato(caro, TOM, A_LIBRAS) == (AMARILLO, "amarillo: puede comerlo pero 12,51 £ pasa de 12 £")
    assert color_del_plato(barato, TOM, A_LIBRAS)[0] == VERDE


def test_tom_no_tiene_dieta_y_solo_mira_los_frutos_secos():
    p = plato("Pastel", 5, frutos_secos=NO_APTO)
    assert color_del_plato(p, TOM, A_LIBRAS) == (ROJO, "rojo: la carta dice que lleva frutos secos")


def test_plato_sin_precio_sale_verde_si_puede_comerlo():
    p = plato("Insalata del giorno", None, gluten=APTO, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, EUROS) == (VERDE, "verde: puede comerlo y no tiene precio en la carta")


def test_sin_moneda_conocida_no_hay_amarillo_por_precio():
    p = plato("Risotto", 99, gluten=APTO, vegetariana=APTO)
    assert color_del_plato(p, LUCIA, None)[0] == VERDE



def test_criterio_4_pregunta_para_el_camarero_en_el_idioma_de_la_carta():
    p = plato("Tagliatelle ai funghi", 11, gluten=NO_DICE, vegetariana=APTO)
    assert preguntas_camarero(p, LUCIA, "it") == ["Questo piatto contiene glutine?"]


def test_una_pregunta_por_cada_cosa_sin_aclarar():
    p = plato("Gnocchi", 10)
    assert preguntas_camarero(p, LUCIA, "fr") == ["Ce plat contient-il du gluten ?", "Ce plat est-il végétarien ?"]


def test_lo_que_la_carta_aclara_no_se_pregunta():
    p = plato("Cacio e pepe", 12, gluten=APTO, vegetariana=APTO)
    assert preguntas_camarero(p, LUCIA, "it") == []


def test_cada_restriccion_tiene_pregunta_en_los_seis_idiomas():
    for plantillas in PREGUNTAS_CAMARERO.values():
        assert set(plantillas) == {"it", "es", "en", "fr", "de", "pt"}
        assert all(p.rstrip().endswith("?") for p in plantillas.values())


def test_idioma_sin_plantilla_pregunta_en_ingles():
    p = plato("Bibimbap", 12000, frutos_secos=NO_DICE)
    assert preguntas_camarero(p, TOM, "ko") == ["Does this dish contain nuts?"]


def test_restriccion_sin_plantilla_no_se_inventa():
    marisco = Perfil("es", "EUR", ["marisco"], None, 20.0, "Lisboa", 3, "cabina")
    assert preguntas_camarero(plato("Arroz", 15), marisco, "pt") == []


ROMA = {"tipico": True, "linea": "pasta típica de Roma"}


def describe(respuestas):
    """LLM de mentira que apunta lo que le preguntan y devuelve lo que se le da."""
    def describir(nombres, destino, idioma):
        describir.preguntado = (nombres, destino, idioma)
        return respuestas
    return describir


def verde(nombre, precio, perfil=LUCIA, cambio=EUROS):
    dice = {r: APTO for r in (["gluten", "vegetariana"] if perfil is LUCIA else ["frutos secos"])}
    return pintar([Plato(nombre, precio=precio, dice=dice)], perfil, cambio)[0]


def test_criterio_7_recomendacion_en_espanol():
    platos = [verde("Cacio e pepe", 12)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", describe({"Cacio e pepe": ROMA}))
    assert texto == (
        "Te recomiendo Cacio e pepe, pasta típica de Roma: "
        "es vegetariano y no lleva gluten según la carta, y cuesta 12 €."
    )


def test_criterio_7_tom_en_ingles_con_el_precio_en_libras():
    platos = [verde("Bacalhau à Brás", 14, TOM, A_LIBRAS)]
    describir = describe({"Bacalhau à Brás": {"tipico": True, "linea": "a classic dish from Lisbon"}})
    texto = recomendacion(platos, TOM, A_LIBRAS, "EUR", describir)
    assert texto == (
        "I recommend Bacalhau à Brás, a classic dish from Lisbon: "
        "it has no nuts according to the menu, and it costs 14 € ≈ 11.68 £."
    )
    assert describir.preguntado == (["Bacalhau à Brás"], "Lisboa", "en")


def test_solo_se_recomiendan_los_verdes():
    rojo = pintar([Plato("Carbonara", precio=12, dice={"gluten": NO_APTO})], LUCIA, EUROS)[0]
    describir = describe({"Cacio e pepe": ROMA, "Carbonara": ROMA})
    texto = recomendacion([rojo, verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", describir)
    assert "Carbonara" not in texto
    assert describir.preguntado[0] == ["Cacio e pepe"]


@pytest.mark.parametrize("linea", [
    "pasta típica de Roma, sin gluten",      # habla de un alérgeno del perfil
    "plato vegetariana de la casa",           # habla de su dieta
    "pasta romana con senza glutine",         # repite lo que la carta cita
    "x" * 101,                                # demasiado larga
    "tonnarellis italianos con queso y pimienta",  # la que dio Qwen 1.5B el 07/12
    "pasta romana de queso",                  # nombra un ingrediente sin «con»
    "a Roman pasta with cheese",              # en inglés
    "un plato típico de baccalà amatriciana", # un ingrediente en italiano
    "a typical Roman pasta dish",             # Lucía oye español, no inglés
])
def test_criterio_8_la_linea_que_habla_de_ingredientes_se_descarta(linea):
    plato = verde("Cacio e pepe", 12)
    plato.citas = {"gluten": "senza glutine"}
    texto = recomendacion([plato], LUCIA, EUROS, "EUR", describe({"Cacio e pepe": {"tipico": True, "linea": linea}}))
    assert texto == "Te recomiendo Cacio e pepe: es vegetariano y no lleva gluten según la carta, y cuesta 12 €."


def test_se_dicen_todos_los_verdes_y_los_tres_primeros_con_su_frase():
    platos = [verde(f"Plato {i}", 10 + i) for i in range(5)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", describe({p.nombre: ROMA for p in platos}))
    assert texto.count("Te recomiendo") == 3
    assert texto.endswith(" También puedes pedir Plato 3 y Plato 4.")


def test_primero_los_tipicos_y_despues_los_demas_del_mas_barato_al_mas_caro():
    platos = [verde("Caro", 14), verde("Sin precio", None), verde("Típico", 13), verde("Barato", 9), verde("Medio", 11)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", describe({"Típico": ROMA}))
    assert [texto.index(n) for n in ("Típico", "Barato", "Medio")] == sorted(texto.index(n) for n in ("Típico", "Barato", "Medio"))
    assert texto.endswith(" También puedes pedir Caro y Sin precio.")


def test_un_verde_que_qwen_no_da_por_tipico_tambien_se_dice():
    # En Colab (6.2), Qwen solo dio por típico el cacio e pepe y la voz se callaba el carciofi.
    platos = [verde("Carciofi alla giudia", 9), verde("Tonnarelli cacio e pepe", 12)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", describe({"Tonnarelli cacio e pepe": ROMA}))
    assert texto == (
        "Te recomiendo Tonnarelli cacio e pepe, pasta típica de Roma: es vegetariano y no lleva gluten según la carta, "
        "y cuesta 12 €. Te recomiendo Carciofi alla giudia: es vegetariano y no lleva gluten según la carta, y cuesta 9 €."
    )


def test_tom_con_cuatro_verdes_los_oye_todos_en_ingles():
    platos = [verde(n, p, TOM, A_LIBRAS) for n, p in [("Carciofi", 9), ("Tonnarelli", 12), ("Tagliatelle", 14), ("Bucatini", 13)]]
    texto = recomendacion(platos, TOM, A_LIBRAS, "EUR", describe({}))
    assert texto.count("I recommend") == 3
    assert texto.endswith(" You can also order Tagliatelle.")


def test_si_el_llm_falla_recomienda_igual_sin_decir_que_es_tipico():
    def describir_roto(nombres, destino, idioma):
        raise RuntimeError("sin memoria en la GPU")

    texto = recomendacion([verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", describir_roto)
    assert texto.startswith("Te recomiendo Cacio e pepe: ")


def test_sin_verdes_lo_dice_y_cuenta_los_caros_y_los_grises():
    platos = pintar([
        Plato("Risotto", precio=18, dice={"gluten": APTO, "vegetariana": APTO}),
        Plato("Tagliatelle", precio=11, dice={"vegetariana": APTO}),
        Plato("Gnocchi", precio=10),
    ], LUCIA, EUROS)
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", describe({}))
    assert texto == (
        "No veo ningún plato que la carta deje claro que puedas comer. "
        "Hay 1 que puedes comer pero se pasa de tu presupuesto. "
        "Hay 2 que la carta no aclara y puedes preguntar al camarero."
    )


def test_sin_verdes_en_ingles_y_en_plural():
    platos = pintar([
        Plato("A", precio=40, dice={"frutos secos": APTO}),
        Plato("B", precio=50, dice={"frutos secos": APTO}),
        Plato("C", precio=10),
    ], TOM, A_LIBRAS)
    assert recomendacion(platos, TOM, A_LIBRAS, "EUR", describe({})) == (
        "I can't see any dish that the menu makes clear you can eat. "
        "There are 2 you can eat but they go over your budget. "
        "There is 1 the menu doesn't make clear, and you can ask the waiter."
    )


@pytest.mark.parametrize("linea", ["un plato típico de pasta romana", "pasta típica de Roma"])
def test_criterio_8_la_linea_que_solo_dice_que_es_y_de_donde_viene_vale(linea):
    texto = recomendacion([verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR",
                          describe({"Cacio e pepe": {"tipico": True, "linea": linea}}))
    assert texto.startswith(f"Te recomiendo Cacio e pepe, {linea}:")


def test_criterio_8_en_ingles_para_tom():
    texto = recomendacion([verde("Cacio e pepe", 12, TOM, A_LIBRAS)], TOM, A_LIBRAS, "EUR",
                          describe({"Cacio e pepe": {"tipico": True, "linea": "a typical Roman pasta dish"}}))
    assert texto.startswith("I recommend Cacio e pepe, a typical Roman pasta dish:")


def test_el_ingrediente_se_busca_como_palabra_entera_y_sin_tildes():
    from unlost.carta import nombra_un_ingrediente

    assert nombra_un_ingrediente("plato con jamon")         # el LLM se come la tilde
    assert not nombra_un_ingrediente("un clásico de Roma")  # «clásico» no es «con»
    assert not nombra_un_ingrediente("a classic dish from Lisbon")  # «classic» no es «ham»


def test_a_tom_no_le_vale_una_linea_en_espanol():
    platos = [verde("Tonnarelli", 12, TOM, A_LIBRAS)]
    texto = recomendacion(platos, TOM, A_LIBRAS, "EUR",
                          describe({"Tonnarelli": {"tipico": True, "linea": "un plato típico de tonnarella italiana"}}))
    assert texto == "I recommend Tonnarelli: it has no nuts according to the menu, and it costs 12 € ≈ 10.01 £."


def test_la_linea_que_repite_el_nombre_del_plato_se_descarta():
    # La que dio Qwen en Colab (6.2) para «Tonnarelli cacio e pepe».
    plato = verde("Tonnarelli cacio e pepe", 12)
    texto = recomendacion([plato], LUCIA, EUROS, "EUR",
                          describe({plato.nombre: {"tipico": True, "linea": "un plato típico de tonnarella"}}))
    assert texto == "Te recomiendo Tonnarelli cacio e pepe: es vegetariano y no lleva gluten según la carta, y cuesta 12 €."


def test_repite_el_nombre_aunque_cambie_la_terminacion():
    from unlost.carta import repite_el_nombre

    assert repite_el_nombre("un plato típico de tonnarella", "Tonnarelli cacio e pepe")
    assert repite_el_nombre("un abbacchio de Roma", "Abbacchio alla romana")
    assert not repite_el_nombre("un plato típico de pasta romana", "Tonnarelli cacio e pepe")
    # «alla» no cuenta como palabra del nombre.
    assert not repite_el_nombre("una receta clásica de la casa", "Carciofi alla giudia")
