"""Las reglas de la carta con platos ya leídos, sin OCR ni LLM (Historia 2)."""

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
    preguntas_camarero,
)
from unlost.perfil import PERFILES_DEMO, Perfil

LUCIA = PERFILES_DEMO["lucia"]  # gluten, vegetariana, 15 € por plato
TOM = PERFILES_DEMO["tom"]      # frutos secos, sin dieta, 25 £ por plato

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
    # 30 € son 25,02 £, y pasa de sus 25 £. 29 € son 24,19 £ y no pasa.
    caro = plato("Bacalhau", 30, frutos_secos=APTO)
    barato = plato("Bacalhau", 29, frutos_secos=APTO)
    assert color_del_plato(caro, TOM, A_LIBRAS) == (AMARILLO, "amarillo: puede comerlo pero 25,02 £ pasa de 25 £")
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
