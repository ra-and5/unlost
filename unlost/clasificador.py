"""Qué funcionalidad pide el viajero. El LLM da la seguridad de cada opción y
el código decide con un umbral."""

import math
from dataclasses import dataclass

FUNCIONALIDADES = ("carta", "cinta", "control", "album")
OPCIONES = FUNCIONALIDADES + ("ninguna",)

MODELO_LLM = "Qwen/Qwen2.5-1.5B-Instruct"

# Ejemplos resueltos que van en la pregunta (few-shot). Marcan las dos
# fronteras que más fallaban en Colab. Cinta y control son las dos del
# aeropuerto y se separan por el sitio (la cinta de equipajes o la bandeja del
# escáner en el control de seguridad). Ninguna y carta hablan las dos de comer y se separan por si
# el viajero tiene una carta delante. Son frases distintas de las de la demo y
# de la prueba a ciegas, para no darle al LLM la respuesta de lo que se evalúa.
EJEMPLOS_PREGUNTA = (
    ("¿Cuál de estos platos no lleva lactosa?", "carta"),
    ("Which of these dishes is vegetarian?", "carta"),
    ("Estoy en el aeropuerto y todavía no veo mi maleta", "cinta"),
    ("I'm at baggage claim, can you spot my bag?", "cinta"),
    ("Acabo de pasar el escáner, ¿sigue todo en mi bandeja?", "control"),
    ("I'm going through security, did I leave anything in the tray?", "control"),
    ("Junta las fotos de Lisboa en un resumen del viaje", "album"),
    ("Turn my holiday pictures into a travel journal", "album"),
    ("¿Dónde puedo cenar cerca del hotel?", "ninguna"),
    ("What time does the museum close?", "ninguna"),
)

# La pregunta cerrada que se le hace al LLM. La frase del viajero va aparte,
# como mensaje del usuario, y puede venir en cualquier idioma. La cinta y el
# control se separan por dónde está el viajero en el aeropuerto (esperando su
# maleta en la cinta o en el control de seguridad con la bandeja del escáner).
PREGUNTA = (
    "Eres el clasificador de Unlost, un asistente de viaje. "
    "Lee lo que pide el viajero y di qué funcionalidad necesita.\n"
    "- carta: quiere saber qué puede comer o pedir de una carta o un menú.\n"
    "- cinta: está en el aeropuerto esperando su equipaje en la cinta y quiere "
    "saber si ya sale su maleta.\n"
    "- control: está en el control de seguridad del aeropuerto y quiere saber "
    "si sigue en la bandeja del escáner todo lo que dejó.\n"
    "- album: quiere un diario o un álbum del viaje con sus fotos.\n"
    "- ninguna: pide otra cosa.\n"
    "Ejemplos:\n"
    + "".join(f"«{frase}» → {opcion}\n" for frase, opcion in EJEMPLOS_PREGUNTA)
    + "Responde solo con una palabra: carta, cinta, control, album o ninguna."
)

_llm = None  # (tokenizador, modelo), se carga la primera vez que hace falta y lo comparte la carta


def cargar_llm():
    global _llm
    if _llm is None:
        # Import aquí dentro para que el resto de Unlost se pueda usar y probar
        # en un equipo sin transformers ni GPU.
        from transformers import AutoModelForCausalLM, AutoTokenizer

        tokenizador = AutoTokenizer.from_pretrained(MODELO_LLM)
        modelo = AutoModelForCausalLM.from_pretrained(MODELO_LLM, torch_dtype="auto", device_map="auto")
        _llm = (tokenizador, modelo)
    return _llm


def logprobs_primer_token(logp, tokenizador) -> dict:
    """Log-probabilidad del primer token de cada opción, sacada del vector logp
    que da el LLM para el token siguiente. Solo el primero porque en Colab dio
    lo mismo que sumar los de toda la palabra y basta una pasada del modelo.
    Para eso los primeros tokens tienen que ser distintos."""
    primeros = {o: tokenizador.encode(o, add_special_tokens=False)[0] for o in OPCIONES}
    if len(set(primeros.values())) < len(OPCIONES):
        raise ValueError(f"dos opciones empiezan por el mismo token y no se distinguen: {primeros}")
    return {o: float(logp[i]) for o, i in primeros.items()}


def logprobs_llm(frase: str) -> dict:
    """Log-probabilidad que da el LLM a cada opción como respuesta a la pregunta.
    No genera texto, mira cuánto espera el primer token de cada opción justo después."""
    import torch

    tokenizador, modelo = cargar_llm()
    conversacion = [
        {"role": "system", "content": PREGUNTA},
        {"role": "user", "content": frase},
    ]
    texto = tokenizador.apply_chat_template(conversacion, tokenize=False, add_generation_prompt=True)
    ids = tokenizador(texto, return_tensors="pt").input_ids.to(modelo.device)
    with torch.no_grad():
        logits = modelo(ids).logits[0, -1]  # lo que espera justo después de la pregunta
    logp = torch.log_softmax(logits.float(), dim=-1)
    return logprobs_primer_token(logp, tokenizador)


def puntuar_opciones(frase: str, logprobs=logprobs_llm) -> dict:
    """Seguridad de cada opción, de 0 a 1 y sumando 1 entre todas (softmax)."""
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
    eleccion: str              # carta, cinta, control, album, ninguna o duda
    motivo: str                # por qué, en una frase, para el registro
    candidatas: tuple = ()     # si es duda, las funcionalidades por las que pregunta (una o dos)


# Lo que dice Unlost en esta historia. Son textos fijos y no los redacta el
# LLM, para que la respuesta no se invente nada y se pueda comprobar en un test.
MENSAJES = {
    "es": {
        "ninguna": (
            "Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, "
            "avisarte cuando salga tu maleta en la cinta, "
            "mirar que no te dejes nada en la bandeja del control y hacerte el diario del viaje."
        ),
        "duda": "No estoy seguro de lo que me pides. ¿Quieres que {} o que {}?",
        "duda_una": "No estoy seguro de lo que me pides. ¿Quieres que {}?",
        "que_quiere": {
            "carta": "mire qué puedes comer",
            "cinta": "mire si ya sale tu maleta",
            "control": "mire si está todo en tu bandeja",
            "album": "haga el diario del viaje",
        },
        "confirmacion": {
            "carta": "Vale, miro la carta.",
            "cinta": "Vale, miro la cinta hasta que salga tu maleta.",
            "control": "Vale, miro tu bandeja.",
            "album": "Vale, hago el diario del viaje.",
        },
    },
    "en": {
        "ninguna": (
            "I can't do that. I can tell you what you can eat from a menu, "
            "let you know when your suitcase comes out on the belt, "
            "make sure you don't leave anything in the security tray and make your travel diary."
        ),
        "duda": "I'm not sure what you're asking. Do you want me to {} or to {}?",
        "duda_una": "I'm not sure what you're asking. Do you want me to {}?",
        "que_quiere": {
            "carta": "check what you can eat",
            "cinta": "check whether your suitcase is out yet",
            "control": "check that everything is in your tray",
            "album": "make your travel diary",
        },
        "confirmacion": {
            "carta": "OK, let me check the menu.",
            "cinta": "OK, let me watch the belt until your suitcase comes out.",
            "control": "OK, let me check your tray.",
            "album": "OK, let me make your travel diary.",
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
