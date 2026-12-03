"""Qué funcionalidad pide el viajero. El LLM da la seguridad de cada opción y
el código decide con un umbral."""

import math
from dataclasses import dataclass

FUNCIONALIDADES = ("carta", "timo", "maleta")
OPCIONES = FUNCIONALIDADES + ("ninguna",)

MODELO_LLM = "Qwen/Qwen2.5-1.5B-Instruct"

# La pregunta cerrada que se le hace al LLM. La frase del viajero va aparte,
# como mensaje del usuario, y puede venir en cualquier idioma.
PREGUNTA = (
    "Eres el clasificador de Unlost, un asistente de viaje. "
    "Lee lo que pide el viajero y di qué funcionalidad necesita.\n"
    "- carta: quiere saber qué puede comer o pedir de una carta o un menú.\n"
    "- timo: quiere saber si le están cobrando de más, si un precio, un ticket, "
    "una factura o un cambio de moneda es justo.\n"
    "- maleta: quiere preparar la maleta o la mochila, o saber qué le falta.\n"
    "- ninguna: pide otra cosa.\n"
    "Responde solo con una palabra: carta, timo, maleta o ninguna."
)

_llm = None  # (tokenizador, modelo), se carga la primera vez que hace falta


def _cargar_llm():
    global _llm
    if _llm is None:
        # Import aquí dentro para que el resto de Unlost se pueda usar y probar
        # en un equipo sin transformers ni GPU.
        from transformers import AutoModelForCausalLM, AutoTokenizer

        tokenizador = AutoTokenizer.from_pretrained(MODELO_LLM)
        modelo = AutoModelForCausalLM.from_pretrained(MODELO_LLM, torch_dtype="auto", device_map="auto")
        _llm = (tokenizador, modelo)
    return _llm


def logprobs_llm(frase: str) -> dict:
    """Log-probabilidad que da el LLM a cada opción como respuesta a la pregunta.
    No genera texto, mira cuánto se espera cada palabra justo después."""
    import torch

    tokenizador, modelo = _cargar_llm()
    conversacion = [
        {"role": "system", "content": PREGUNTA},
        {"role": "user", "content": frase},
    ]
    texto = tokenizador.apply_chat_template(conversacion, tokenize=False, add_generation_prompt=True)
    ids_pregunta = tokenizador(texto, return_tensors="pt").input_ids
    n = ids_pregunta.shape[1]

    resultado = {}
    for opcion in OPCIONES:
        ids_opcion = tokenizador(opcion, add_special_tokens=False, return_tensors="pt").input_ids
        ids = torch.cat([ids_pregunta, ids_opcion], dim=1).to(modelo.device)
        with torch.no_grad():
            logits = modelo(ids).logits[0]
        # La posición i predice el token i + 1, así que los tokens de la opción
        # (desde n) los predicen las posiciones desde n - 1.
        logp = torch.log_softmax(logits[:-1].float(), dim=-1)
        tokens_opcion = ids[0, n:]
        resultado[opcion] = logp[n - 1:].gather(1, tokens_opcion.unsqueeze(1)).sum().item()
    return resultado


def puntuar_opciones(frase: str, logprobs=logprobs_llm) -> dict:
    """Seguridad de cada opción, de 0 a 1 y sumando 1 entre las cuatro (softmax)."""
    puntos = logprobs(frase)
    maximo = max(puntos.values())  # se resta para que exp no se desborde
    exponenciales = {o: math.exp(p - maximo) for o, p in puntos.items()}
    total = sum(exponenciales.values())
    return {o: e / total for o, e in exponenciales.items()}

# Si la opción más segura no llega al umbral, Unlost no se fía y pregunta.
# Ajustado en Colab el 03/12. Los aciertos más flojos dieron 0,81 y una charla
# que no era para Unlost («¿Eres del Barça o del Madrid?») dio carta con 0,504.
UMBRAL = 0.7


@dataclass
class Decision:
    eleccion: str              # carta, timo, maleta, ninguna o duda
    motivo: str                # por qué, en una frase, para el registro
    candidatas: tuple = ()     # si es duda, las funcionalidades por las que pregunta (una o dos)


# Lo que dice Unlost en esta historia. Son textos fijos y no los redacta el
# LLM, para que la respuesta no se invente nada y se pueda comprobar en un test.
MENSAJES = {
    "es": {
        "ninguna": (
            "Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, "
            "si te están timando con un precio o un cambio de moneda, "
            "y qué te falta en la maleta."
        ),
        "duda": "No estoy seguro de lo que me pides. ¿Quieres saber {} o {}?",
        "duda_una": "No estoy seguro de lo que me pides. ¿Quieres que mire {}?",
        "que_quiere": {
            "carta": "qué puedes comer",
            "timo": "si el precio es justo",
            "maleta": "qué te falta en la maleta",
        },
        "confirmacion": {
            "carta": "Vale, miro la carta.",
            "timo": "Vale, miro si el precio es justo.",
            "maleta": "Vale, miro qué llevas en la maleta.",
        },
    },
    "en": {
        "ninguna": (
            "I can't do that. I can tell you what you can eat from a menu, "
            "whether a price or an exchange rate is a rip-off, "
            "and what's missing from your suitcase."
        ),
        "duda": "I'm not sure what you're asking. Do you want to know {} or {}?",
        "duda_una": "I'm not sure what you're asking. Do you want me to check {}?",
        "que_quiere": {
            "carta": "what you can eat",
            "timo": "whether the price is fair",
            "maleta": "what's missing from your suitcase",
        },
        "confirmacion": {
            "carta": "OK, let me check the menu.",
            "timo": "OK, let me check whether the price is fair.",
            "maleta": "OK, let me check what's in your suitcase.",
        },
    },
}


def mensaje(decision: "Decision", idioma: str) -> str:
    textos = MENSAJES[idioma]
    if decision.eleccion == "ninguna":
        return textos["ninguna"]
    if decision.eleccion == "duda":
        que_quiere = [textos["que_quiere"][c] for c in decision.candidatas]
        if len(que_quiere) == 1:
            return textos["duda_una"].format(*que_quiere)
        return textos["duda"].format(*que_quiere)
    return textos["confirmacion"][decision.eleccion]


def _por_que_preguntar(seguridades: dict) -> tuple:
    """Las dos opciones más probables, sin «ninguna». Si «ninguna» es una de
    las dos, solo queda la otra, y no se ofrece una tercera que casi no puntúa."""
    ordenadas = sorted(OPCIONES, key=lambda o: seguridades.get(o, 0.0), reverse=True)
    return tuple(o for o in ordenadas[:2] if o != "ninguna")


def decidir(seguridades: dict) -> Decision:
    candidatas = _por_que_preguntar(seguridades)

    desconocidas = set(seguridades) - set(OPCIONES)
    if desconocidas:
        return Decision("duda", f"el modelo devolvió opciones desconocidas {sorted(desconocidas)}", candidatas)

    ordenadas = sorted(OPCIONES, key=lambda o: seguridades.get(o, 0.0), reverse=True)
    primera = ordenadas[0]
    s1 = seguridades.get(primera, 0.0)

    if s1 < UMBRAL:
        return Decision("duda", f"{primera} con {s1:.2f}, por debajo del umbral {UMBRAL}", candidatas)
    return Decision(primera, f"{primera} con {s1:.2f}, por encima del umbral {UMBRAL}")
