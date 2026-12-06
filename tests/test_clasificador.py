import json
import re
from pathlib import Path

import pytest

from unlost.clasificador import (
    EJEMPLOS_PREGUNTA,
    FUNCIONALIDADES,
    MENSAJES,
    OPCIONES,
    PREGUNTA,
    Decision,
    decidir,
    logprobs_primer_token,
    mensaje,
    puntuar_opciones,
)
from unlost.perfil import IDIOMAS


def seguras(**valores):
    """Seguridades con todas las opciones, a 0 las que no se dan."""
    return {o: valores.get(o, 0.0) for o in OPCIONES}


def test_las_opciones_son_las_cuatro_funcionalidades_y_ninguna():
    assert FUNCIONALIDADES == ("carta", "cinta", "preparar", "album")
    assert OPCIONES == FUNCIONALIDADES + ("ninguna",)


def test_la_pregunta_al_llm_describe_cada_opcion():
    for opcion in OPCIONES:
        assert f"- {opcion}:" in PREGUNTA


def test_la_pregunta_separa_cinta_y_preparar_por_la_situacion():
    # Las dos hablan de maletas, así que se distinguen por lo que quiere hacer.
    assert "aeropuerto" in PREGUNTA
    assert "antes del viaje" in PREGUNTA


@pytest.mark.parametrize(
    "seguridades, esperada",
    [
        (seguras(carta=0.90, cinta=0.04, preparar=0.03, album=0.01, ninguna=0.02), "carta"),
        (seguras(carta=0.02, cinta=0.85, preparar=0.10, album=0.01, ninguna=0.02), "cinta"),
        (seguras(carta=0.02, cinta=0.03, preparar=0.92, album=0.01, ninguna=0.02), "preparar"),
        (seguras(carta=0.02, cinta=0.02, preparar=0.03, album=0.88, ninguna=0.05), "album"),
        (seguras(carta=0.05, cinta=0.03, preparar=0.04, album=0.03, ninguna=0.85), "ninguna"),
    ],
)
def test_elige_la_opcion_clara(seguridades, esperada):
    # Criterios 1, 2, 3, 10 y 5
    decision = decidir(seguridades)
    assert decision.eleccion == esperada
    assert esperada in decision.motivo


def test_duda_si_ninguna_llega_al_umbral():
    decision = decidir(seguras(carta=0.35, cinta=0.25, preparar=0.20, album=0.10, ninguna=0.10))
    assert decision.eleccion == "duda"
    assert "umbral" in decision.motivo
    assert decision.candidatas == ("carta", "cinta")


# Criterio 6, «mira mi maleta». Vale para la cinta y para preparar.
MIRA_MI_MALETA = seguras(cinta=0.48, preparar=0.45, carta=0.02, album=0.02, ninguna=0.03)


def test_criterio_6_duda_entre_cinta_y_preparar():
    decision = decidir(MIRA_MI_MALETA)
    assert decision.eleccion == "duda"
    assert "umbral" in decision.motivo
    assert decision.candidatas == ("cinta", "preparar")


def test_charla_que_no_es_para_unlost_no_pasa_el_umbral():
    # En Colab, «¿Eres del Barça o del Madrid?» dio 0,504 a la opción más
    # segura. Con umbral 0,5 se colaba.
    decision = decidir(seguras(carta=0.504, preparar=0.24, ninguna=0.24, cinta=0.016))
    assert decision.eleccion == "duda"


def test_el_acierto_mas_flojo_de_colab_pasa_el_umbral():
    # El acierto más flojo de la base en Colab dio 0,81.
    decision = decidir(seguras(preparar=0.81, ninguna=0.17, carta=0.01, cinta=0.01))
    assert decision.eleccion == "preparar"


def test_justo_en_el_umbral_se_fia():
    decision = decidir(seguras(carta=0.70, cinta=0.10, preparar=0.10, ninguna=0.10))
    assert decision.eleccion == "carta"


# Una frase que roza una funcionalidad pero que el LLM ve más como ninguna.
CASI_NINGUNA = seguras(ninguna=0.59, album=0.40, preparar=0.01)


def test_duda_con_ninguna_entre_las_dos_primeras_pregunta_solo_por_la_otra():
    decision = decidir(CASI_NINGUNA)
    assert decision.eleccion == "duda"
    assert decision.candidatas == ("album",)


def test_duda_con_ninguna_segunda_pregunta_solo_por_la_primera():
    decision = decidir(seguras(carta=0.50, ninguna=0.45, cinta=0.04, preparar=0.01))
    assert decision.candidatas == ("carta",)


def test_etiqueta_desconocida_es_duda():
    decision = decidir({"carta": 0.10, "timo": 0.90})
    assert decision.eleccion == "duda"
    assert "timo" in decision.motivo


def test_hay_mensajes_para_cada_idioma_del_perfil():
    assert set(MENSAJES) == set(IDIOMAS)


@pytest.mark.parametrize(
    "idioma, esperado",
    [
        ("es", "Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, "
               "avisarte cuando salga tu maleta en la cinta, "
               "decirte qué te falta en la maleta y hacerte el diario del viaje."),
        ("en", "I can't do that. I can tell you what you can eat from a menu, "
               "let you know when your suitcase comes out on the belt, "
               "tell you what's missing from your suitcase and make your travel diary."),
    ],
)
def test_mensaje_de_ninguna_recuerda_las_cuatro_cosas(idioma, esperado):
    # Criterio 5
    assert mensaje(Decision("ninguna", ""), idioma) == esperado


@pytest.mark.parametrize(
    "idioma, esperado",
    [
        ("es", "No estoy seguro de lo que me pides. "
               "¿Quieres que mire si ya sale tu maleta o que mire qué te falta en la maleta?"),
        ("en", "I'm not sure what you're asking. Do you want me to check whether your "
               "suitcase is out yet or to check what's missing from your suitcase?"),
    ],
)
def test_criterio_6_mensaje_pregunta_entre_cinta_y_preparar(idioma, esperado):
    assert mensaje(decidir(MIRA_MI_MALETA), idioma) == esperado


@pytest.mark.parametrize(
    "idioma, esperado",
    [
        ("es", "No estoy seguro de lo que me pides. ¿Quieres que haga el diario del viaje?"),
        ("en", "I'm not sure what you're asking. Do you want me to make your travel diary?"),
    ],
)
def test_mensaje_de_duda_con_ninguna_no_ofrece_una_tercera(idioma, esperado):
    texto = mensaje(decidir(CASI_NINGUNA), idioma)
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
        ("es", "cinta", "Vale, miro la cinta hasta que salga tu maleta."),
        ("es", "preparar", "Vale, miro qué llevas en la maleta."),
        ("es", "album", "Vale, hago el diario del viaje."),
        ("en", "carta", "OK, let me check the menu."),
        ("en", "cinta", "OK, let me watch the belt until your suitcase comes out."),
        ("en", "preparar", "OK, let me check what's in your suitcase."),
        ("en", "album", "OK, let me make your travel diary."),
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
    return {"carta": -0.1, "cinta": -2.5, "preparar": -4.0, "album": -5.0, "ninguna": -3.0}


def test_las_seguridades_suman_uno():
    seguridades = puntuar_opciones("¿qué puedo comer aquí?", logprobs=llm_de_mentira)
    assert set(seguridades) == set(OPCIONES)
    assert sum(seguridades.values()) == pytest.approx(1.0)
    assert all(0 < s < 1 for s in seguridades.values())


def test_las_seguridades_respetan_el_orden_del_llm():
    seguridades = puntuar_opciones("¿qué puedo comer aquí?", logprobs=llm_de_mentira)
    assert sorted(seguridades, key=seguridades.get, reverse=True) == [
        "carta", "cinta", "ninguna", "preparar", "album"
    ]
    assert decidir(seguridades).eleccion == "carta"


def test_log_probabilidades_muy_negativas_no_desbordan():
    seguridades = puntuar_opciones("x", logprobs=lambda f: {o: -1000.0 for o in OPCIONES})
    assert seguridades == pytest.approx({o: 1 / len(OPCIONES) for o in OPCIONES})


# Tokens de cada opción con el tokenizador de Qwen2.5-1.5B-Instruct, sacados el
# 06/12. Tienen de uno a tres tokens y cada una empieza por uno distinto.
TOKENS_QWEN = {
    "carta": [11452, 64],          # cart · a
    "cinta": [66, 33469],          # c · inta
    "preparar": [1726, 1732, 277], # pre · par · ar
    "album": [21011],              # album
    "ninguna": [1229, 8565],       # ning · una
}


class TokenizadorDeMentira:
    def __init__(self, tokens):
        self.tokens = tokens

    def encode(self, texto, add_special_tokens=True):
        assert add_special_tokens is False
        return self.tokens[texto]


def test_solo_cuenta_el_primer_token_de_cada_opcion():
    # Un vector de log-probabilidades con un valor distinto en cada token que
    # interesa, y muy bajo en los demás.
    logp = [-50.0] * 70000
    for opcion, valor in zip(OPCIONES, (-1.0, -2.0, -3.0, -4.0, -5.0)):
        logp[TOKENS_QWEN[opcion][0]] = valor
    for resto in (64, 33469, 1732, 277, 8565):
        logp[resto] = -0.5  # los tokens que siguen al primero no deben contar

    puntos = logprobs_primer_token(logp, TokenizadorDeMentira(TOKENS_QWEN))
    assert puntos == {"carta": -1.0, "cinta": -2.0, "preparar": -3.0, "album": -4.0, "ninguna": -5.0}


def test_una_opcion_larga_no_sale_castigada():
    # Con la suma, preparar (tres tokens) perdía frente a carta aunque el LLM
    # empezara a escribirla con más seguridad. Es el fallo de Colab del 06/12.
    logp = [-50.0] * 70000
    logp[1726] = -0.2   # pre
    logp[11452] = -1.8  # cart
    puntos = logprobs_primer_token(logp, TokenizadorDeMentira(TOKENS_QWEN))
    seguridades = puntuar_opciones("preparar la maleta", logprobs=lambda f: puntos)
    assert decidir(seguridades).eleccion == "preparar"


def test_dos_opciones_con_el_mismo_primer_token_no_se_aceptan():
    tokens = dict(TOKENS_QWEN, cinta=[11452, 999])  # empieza como carta
    with pytest.raises(ValueError, match="mismo token"):
        logprobs_primer_token([0.0] * 70000, TokenizadorDeMentira(tokens))


def test_los_ejemplos_de_la_pregunta_cubren_las_cinco_opciones():
    assert {opcion for _, opcion in EJEMPLOS_PREGUNTA} == set(OPCIONES)


def test_cada_ejemplo_esta_resuelto_en_la_pregunta():
    for frase, opcion in EJEMPLOS_PREGUNTA:
        assert f"«{frase}» → {opcion}\n" in PREGUNTA
    # La orden de contestar con una palabra va después de los ejemplos.
    assert PREGUNTA.index("Ejemplos:") < PREGUNTA.index("Responde solo con una palabra")


def frases_de(opcion):
    return [frase.lower() for frase, o in EJEMPLOS_PREGUNTA if o == opcion]


def test_marcan_la_frontera_entre_cinta_y_preparar():
    # Las dos hablan de la maleta y solo cambia la situación.
    assert any("maleta" in f and "aeropuerto" in f for f in frases_de("cinta"))
    assert any("maleta" in f and "haciendo" in f for f in frases_de("preparar"))


def test_marcan_la_frontera_entre_ninguna_y_carta():
    # Comer sin tener una carta delante es ninguna.
    assert any("cenar" in f for f in frases_de("ninguna"))
    assert any("platos" in f or "dishes" in f for f in frases_de("carta"))


def normalizada(frase):
    return re.sub(r"[^\w ]", "", frase.lower()).strip()


# Lo que dicen los audios de la prueba a ciegas, según lo oyó Whisper en Colab.
# A propósito no está en libres.json, por eso se apunta aquí.
FRASES_A_CIEGAS = (
    "¿Qué se puede morfar acá?",
    "Me están choriendo",
    "Do I have everything in my suitcase?",
    "¿Eres del Barça o del Madrid?",
    "¿Está bien el precio que me cobra por este plato?",
)


def test_los_ejemplos_no_son_frases_de_la_demo_ni_de_la_prueba_a_ciegas():
    raiz = Path(__file__).resolve().parent.parent
    demo = [e["frase"] for e in json.loads((raiz / "ejemplos" / "ejemplos.json").read_text(encoding="utf-8"))]
    evaluadas = {normalizada(f) for f in demo + list(FRASES_A_CIEGAS)}
    for frase, _ in EJEMPLOS_PREGUNTA:
        ejemplo = normalizada(frase)
        for evaluada in evaluadas:
            assert evaluada not in ejemplo and ejemplo not in evaluada, (frase, evaluada)
