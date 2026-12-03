import pytest

from unlost.clasificador import (
    FUNCIONALIDADES,
    MENSAJES,
    OPCIONES,
    Decision,
    decidir,
    mensaje,
    puntuar_opciones,
)
from unlost.perfil import IDIOMAS


@pytest.mark.parametrize(
    "seguridades, esperada",
    [
        ({"carta": 0.90, "timo": 0.05, "maleta": 0.03, "ninguna": 0.02}, "carta"),
        ({"carta": 0.05, "timo": 0.85, "maleta": 0.05, "ninguna": 0.05}, "timo"),
        ({"carta": 0.02, "timo": 0.03, "maleta": 0.92, "ninguna": 0.03}, "maleta"),
        ({"carta": 0.05, "timo": 0.05, "maleta": 0.05, "ninguna": 0.85}, "ninguna"),
    ],
)
def test_elige_la_opcion_clara(seguridades, esperada):
    decision = decidir(seguridades)
    assert decision.eleccion == esperada
    assert esperada in decision.motivo


def test_duda_si_ninguna_llega_al_umbral():
    decision = decidir({"carta": 0.40, "timo": 0.30, "maleta": 0.20, "ninguna": 0.10})
    assert decision.eleccion == "duda"
    assert "umbral" in decision.motivo
    assert decision.candidatas == ("carta", "timo")


def test_duda_si_carta_y_timo_empatan():
    # Criterio 6, «¿Merece la pena comer aquí?» delante de una carta para turistas.
    decision = decidir({"carta": 0.55, "timo": 0.40, "maleta": 0.03, "ninguna": 0.02})
    assert decision.eleccion == "duda"
    assert "umbral" in decision.motivo
    assert decision.candidatas == ("carta", "timo")


def test_charla_que_no_es_para_unlost_no_pasa_el_umbral():
    # libre_4 en Colab, «¿Eres del Barça o del Madrid?». Con umbral 0,5 salía carta.
    decision = decidir({"carta": 0.504, "maleta": 0.24, "ninguna": 0.24, "timo": 0.016})
    assert decision.eleccion == "duda"


def test_el_acierto_mas_flojo_de_colab_pasa_el_umbral():
    # libre_2 en Colab, «Me están choriendo».
    decision = decidir({"timo": 0.81, "ninguna": 0.17, "carta": 0.01, "maleta": 0.01})
    assert decision.eleccion == "timo"


def test_justo_en_el_umbral_se_fia():
    decision = decidir({"carta": 0.70, "timo": 0.10, "maleta": 0.10, "ninguna": 0.10})
    assert decision.eleccion == "carta"


# libre_5 en Colab, «Está bien el precio que me cobra por este plato».
LIBRE_5 = {"ninguna": 0.59, "timo": 0.40, "maleta": 0.01, "carta": 0.00}


def test_duda_con_ninguna_entre_las_dos_primeras_pregunta_solo_por_la_otra():
    decision = decidir(LIBRE_5)
    assert decision.eleccion == "duda"
    assert decision.candidatas == ("timo",)


def test_duda_con_ninguna_segunda_pregunta_solo_por_la_primera():
    decision = decidir({"carta": 0.50, "ninguna": 0.45, "timo": 0.04, "maleta": 0.01})
    assert decision.candidatas == ("carta",)


def test_etiqueta_desconocida_es_duda():
    decision = decidir({"carta": 0.10, "tiempo": 0.90})
    assert decision.eleccion == "duda"
    assert "tiempo" in decision.motivo


def test_hay_mensajes_para_cada_idioma_del_perfil():
    assert set(MENSAJES) == set(IDIOMAS)


@pytest.mark.parametrize(
    "idioma, esperado",
    [
        ("es", "Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, "
               "si te están timando con un precio o un cambio de moneda, "
               "y qué te falta en la maleta."),
        ("en", "I can't do that. I can tell you what you can eat from a menu, "
               "whether a price or an exchange rate is a rip-off, "
               "and what's missing from your suitcase."),
    ],
)
def test_mensaje_de_ninguna_recuerda_las_tres_cosas(idioma, esperado):
    # Criterio 5
    assert mensaje(Decision("ninguna", ""), idioma) == esperado


@pytest.mark.parametrize(
    "idioma, esperado",
    [
        ("es", "No estoy seguro de lo que me pides. "
               "¿Quieres saber qué puedes comer o si el precio es justo?"),
        ("en", "I'm not sure what you're asking. "
               "Do you want to know what you can eat or whether the price is fair?"),
    ],
)
def test_mensaje_de_duda_pregunta_entre_las_dos(idioma, esperado):
    # Criterio 6
    assert mensaje(Decision("duda", "", ("carta", "timo")), idioma) == esperado


@pytest.mark.parametrize(
    "idioma, esperado",
    [
        ("es", "No estoy seguro de lo que me pides. ¿Quieres que mire si el precio es justo?"),
        ("en", "I'm not sure what you're asking. Do you want me to check whether the price is fair?"),
    ],
)
def test_mensaje_de_duda_con_ninguna_no_ofrece_una_tercera(idioma, esperado):
    texto = mensaje(decidir(LIBRE_5), idioma)
    assert texto == esperado
    assert "maleta" not in texto and "suitcase" not in texto


@pytest.mark.parametrize("funcionalidad", FUNCIONALIDADES)
def test_cada_funcionalidad_tiene_su_pregunta_de_una_sola_opcion(funcionalidad):
    for idioma in MENSAJES:
        assert mensaje(Decision("duda", "", (funcionalidad,)), idioma).endswith("?")


@pytest.mark.parametrize(
    "idioma, funcionalidad, esperado",
    [
        ("es", "carta", "Vale, miro la carta."),
        ("es", "timo", "Vale, miro si el precio es justo."),
        ("es", "maleta", "Vale, miro qué llevas en la maleta."),
        ("en", "carta", "OK, let me check the menu."),
        ("en", "timo", "OK, let me check whether the price is fair."),
        ("en", "maleta", "OK, let me check what's in your suitcase."),
    ],
)
def test_confirmacion_de_cada_funcionalidad(idioma, funcionalidad, esperado):
    assert mensaje(Decision(funcionalidad, ""), idioma) == esperado


def test_cada_idioma_tiene_todas_las_funcionalidades():
    for textos in MENSAJES.values():
        assert set(textos["que_quiere"]) == set(FUNCIONALIDADES)
        assert set(textos["confirmacion"]) == set(FUNCIONALIDADES)


def llm_de_mentira(frase):
    # Log-probabilidades fijas, como las que daría el LLM a «¿qué puedo comer aquí?»
    return {"carta": -0.1, "timo": -2.5, "maleta": -4.0, "ninguna": -3.0}


def test_las_seguridades_suman_uno():
    seguridades = puntuar_opciones("¿qué puedo comer aquí?", logprobs=llm_de_mentira)
    assert set(seguridades) == set(OPCIONES)
    assert sum(seguridades.values()) == pytest.approx(1.0)
    assert all(0 < s < 1 for s in seguridades.values())


def test_las_seguridades_respetan_el_orden_del_llm():
    seguridades = puntuar_opciones("¿qué puedo comer aquí?", logprobs=llm_de_mentira)
    assert sorted(seguridades, key=seguridades.get, reverse=True) == ["carta", "timo", "ninguna", "maleta"]
    assert decidir(seguridades).eleccion == "carta"


def test_log_probabilidades_muy_negativas_no_desbordan():
    seguridades = puntuar_opciones("x", logprobs=lambda f: {o: -1000.0 for o in OPCIONES})
    assert seguridades == pytest.approx({o: 0.25 for o in OPCIONES})
