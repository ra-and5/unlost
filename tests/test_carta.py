"""Las reglas de la carta con platos ya leídos, sin OCR ni LLM (Historia 2)."""

import pytest

from unlost.cambio import Cambio
from unlost.carta import (
    AMARILLO,
    APTO,
    GRIS,
    IDIOMAS_CARTA,
    NO_APTO,
    NO_DICE,
    PREGUNTAS_CAMARERO,
    ROJO,
    VERDE,
    Plato,
    color_del_plato,
    json_de,
    pintar,
    preguntas_camarero,
    recomendacion,
    tipicos_de,
    verdes_en_orden,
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


def test_cada_restriccion_tiene_pregunta_en_los_siete_idiomas():
    for plantillas in PREGUNTAS_CAMARERO.values():
        assert set(plantillas) == set(IDIOMAS_CARTA) == {"it", "es", "en", "fr", "de", "pt", "zh"}
        assert all(p.rstrip().endswith(("?", "？")) for p in plantillas.values())


def test_criterio_4_pregunta_para_el_camarero_en_chino():
    p = plato("小笼包", 34)
    assert preguntas_camarero(p, LUCIA, "zh") == ["这道菜含有麸质吗？", "这道菜是素食吗？"]


def test_criterio_7_tipicos_de_la_cocina_china():
    verde = plato("素炒时蔬", 38, frutos_secos=APTO)
    verde.color = VERDE
    preguntado = []
    assert tipicos_de([verde], lambda nombres, cocina: preguntado.append(cocina) or nombres, "zh") == {"素炒时蔬"}
    assert preguntado == ["china"]


def test_idioma_sin_plantilla_pregunta_en_ingles():
    p = plato("Bibimbap", 12000, frutos_secos=NO_DICE)
    assert preguntas_camarero(p, TOM, "ko") == ["Does this dish contain nuts?"]


def test_restriccion_sin_plantilla_no_se_inventa():
    marisco = Perfil("es", "EUR", ["marisco"], None, 20.0, "Lisboa", 3, "cabina")
    assert preguntas_camarero(plato("Arroz", 15), marisco, "pt") == []


def tipicos(*nombres):
    """LLM de mentira que apunta lo que le preguntan y da por típicos los nombres dados."""
    def preguntar(platos, cocina):
        preguntar.preguntado = (platos, cocina)
        return list(nombres)
    return preguntar


def verde(nombre, precio, perfil=LUCIA, cambio=EUROS):
    dice = {r: APTO for r in (["gluten", "vegetariana"] if perfil is LUCIA else ["frutos secos"])}
    return pintar([Plato(nombre, precio=precio, dice=dice)], perfil, cambio)[0]


def test_criterio_7_recomendacion_en_espanol():
    texto = recomendacion([verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", tipicos("Cacio e pepe"), "it")
    assert texto == "Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €."


def test_criterio_7_tom_en_ingles_con_el_precio_en_libras():
    # Tom va a Lisboa, pero la carta está en italiano: la amatriciana es típica de Italia, no de Lisboa.
    preguntar = tipicos("Bucatini all'amatriciana")
    platos = [verde("Bucatini all'amatriciana", 13, TOM, A_LIBRAS)]
    texto = recomendacion(platos, TOM, A_LIBRAS, "EUR", preguntar, "it")
    assert texto == (
        "I recommend Bucatini all'amatriciana, a typical Italian dish: "
        "it has no nuts according to the menu, and it costs 13 € ≈ 10.84 £."
    )
    assert preguntar.preguntado == (["Bucatini all'amatriciana"], "italiana")


def test_sin_idioma_de_la_carta_no_se_pregunta_que_es_tipico():
    texto = recomendacion([verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", lambda p, c: pytest.fail("no hace falta"))
    assert texto.startswith("Te recomiendo Cacio e pepe: ")


def test_criterio_8_la_voz_no_dice_nada_que_no_escriba_el_codigo():
    # Qwen solo responde qué platos son típicos. Lo que diga de más no llega a la voz.
    def charlatan(platos, cocina):
        return ["Cacio e pepe", "tonnarellis italianos con queso y pimienta"]

    texto = recomendacion([verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", charlatan, "it")
    assert texto == "Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €."


def test_solo_se_pregunta_por_los_verdes():
    rojo = pintar([Plato("Carbonara", precio=12, dice={"gluten": NO_APTO})], LUCIA, EUROS)[0]
    preguntar = tipicos("Cacio e pepe", "Carbonara")
    texto = recomendacion([rojo, verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", preguntar, "it")
    assert "Carbonara" not in texto
    assert preguntar.preguntado[0] == ["Cacio e pepe"]


def test_se_dicen_los_tres_primeros_verdes_con_su_porque_y_los_demas_se_cuentan():
    platos = [verde(f"Plato {i}", 10 + i) for i in range(5)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", tipicos())
    assert texto.count("Te recomiendo") == 3
    assert texto.endswith(" Hay 2 más en verde en la foto.")
    assert "Plato 3" not in texto and "Plato 4" not in texto


def test_primero_los_tipicos_y_despues_los_demas_del_mas_barato_al_mas_caro():
    platos = [verde("Caro", 14), verde("Sin precio", None), verde("Típico", 13), verde("Barato", 9), verde("Medio", 11)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", tipicos("Típico"), "it")
    posiciones = [texto.index(n) for n in ("Típico", "Barato", "Medio")]
    assert posiciones == sorted(posiciones)
    assert texto.endswith(" Hay 2 más en verde en la foto.")


def test_un_verde_que_qwen_no_da_por_tipico_tambien_se_dice():
    # En Colab (6.2), Qwen solo dio por típico el cacio e pepe y la voz se callaba el carciofi.
    platos = [verde("Carciofi alla giudia", 9), verde("Tonnarelli cacio e pepe", 12)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", tipicos("Tonnarelli cacio e pepe"), "it")
    assert texto == (
        "Te recomiendo Tonnarelli cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, "
        "y cuesta 12 €. Te recomiendo Carciofi alla giudia: es vegetariano y no lleva gluten según la carta, y cuesta 9 €."
    )


def test_tom_con_cuatro_verdes_oye_tres_y_el_que_falta_en_ingles():
    platos = [verde(n, p, TOM, A_LIBRAS) for n, p in [("Carciofi", 9), ("Tonnarelli", 12), ("Tagliatelle", 14), ("Bucatini", 13)]]
    texto = recomendacion(platos, TOM, A_LIBRAS, "EUR", tipicos())
    assert texto.count("I recommend") == 3
    assert texto.endswith(" There is 1 more in green in the photo.")


def test_si_el_llm_falla_recomienda_igual_sin_decir_que_es_tipico():
    def roto(platos, cocina):
        raise RuntimeError("sin memoria en la GPU")

    texto = recomendacion([verde("Cacio e pepe", 12)], LUCIA, EUROS, "EUR", roto, "it")
    assert texto.startswith("Te recomiendo Cacio e pepe: ")


def test_sin_verdes_lo_dice_y_cuenta_los_caros_y_los_grises():
    platos = pintar([
        Plato("Risotto", precio=18, dice={"gluten": APTO, "vegetariana": APTO}),
        Plato("Tagliatelle", precio=11, dice={"vegetariana": APTO}),
        Plato("Gnocchi", precio=10),
    ], LUCIA, EUROS)
    assert recomendacion(platos, LUCIA, EUROS, "EUR", tipicos()) == (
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
    assert recomendacion(platos, TOM, A_LIBRAS, "EUR", tipicos()) == (
        "I can't see any dish that the menu makes clear you can eat. "
        "There are 2 you can eat but they go over your budget. "
        "There is 1 the menu doesn't make clear, and you can ask the waiter."
    )


@pytest.mark.parametrize("texto, esperado", [
    ('["Cacio e pepe"]', ["Cacio e pepe"]),
    ('```json\n{"idioma": "it", "platos": []}\n```', {"idioma": "it", "platos": []}),
    ('Aquí lo tienes: {"Cacio e pepe": {"tipico": true}} Espero que ayude.', {"Cacio e pepe": {"tipico": True}}),
])
def test_json_de_la_respuesta_del_llm(texto, esperado):
    assert json_de(texto) == esperado


@pytest.mark.parametrize("texto", ["No sé qué platos son típicos.", '["Cacio e pepe"'])
def test_respuesta_sin_json_valido_lanza_error(texto):
    with pytest.raises(ValueError):
        json_de(texto)


# Qwen solo dice qué platos son típicos del destino.

def test_tipicos_con_qwen_solo_devuelve_nombres_que_se_le_dieron(monkeypatch):
    import unlost.carta as carta_

    monkeypatch.setattr(carta_, "preguntar_al_llm",
                        lambda instrucciones, contenido: ["Cacio e pepe", "un plato típico de tonnarella"])
    assert carta_.tipicos_con_qwen(["Cacio e pepe", "Carbonara"], "Roma") == ["Cacio e pepe"]
    monkeypatch.setattr(carta_, "preguntar_al_llm", lambda instrucciones, contenido: {"Cacio e pepe": True})
    assert carta_.tipicos_con_qwen(["Cacio e pepe"], "Roma") == []


def test_los_verdes_en_el_orden_de_la_voz():
    rojo = pintar([Plato("Carbonara", precio=5, dice={"gluten": NO_APTO})], LUCIA, EUROS)[0]
    platos = [verde("Caro", 14), rojo, verde("Típico", 13), verde("Barato", 9)]
    nombres = [p.nombre for p in verdes_en_orden(platos, {"Típico"})]
    assert nombres == ["Típico", "Barato", "Caro"]


def test_numerar_dice_cada_verde_con_su_numero():
    platos = [verde(f"Plato {i}", 10 + i) for i in range(4)]
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", tipicos(), numerar=True)
    assert texto.startswith("Te recomiendo el 1, Plato 0:")
    assert "Te recomiendo el 3, Plato 2:" in texto
    assert texto.endswith(" Hay 1 más en verde en la foto.")


def test_numerar_en_ingles():
    platos = [verde("Carciofi", 9, TOM, A_LIBRAS)]
    texto = recomendacion(platos, TOM, A_LIBRAS, "EUR", tipicos(), numerar=True)
    assert texto.startswith("I recommend number 1, Carciofi")


def test_con_los_tipicos_ya_preguntados_no_se_vuelve_a_preguntar():
    platos = [verde("Carciofi alla giudia", 9), verde("Tonnarelli cacio e pepe", 12)]
    de_aqui = tipicos_de(platos, tipicos("Tonnarelli cacio e pepe"), "it")
    assert de_aqui == {"Tonnarelli cacio e pepe"}
    texto = recomendacion(platos, LUCIA, EUROS, "EUR", lambda p, c: pytest.fail("ya se preguntó"), "it", de_aqui)
    assert texto.startswith("Te recomiendo Tonnarelli cacio e pepe, típico de Italia")
