"""La carta sin sustos. El color de cada plato sale de lo que pone la carta y
del perfil, y lo que la carta no dice no se adivina."""

import json
from dataclasses import dataclass, field

from unlost.cambio import Cambio, importe, precio_convertido
from unlost.clasificador import cargar_llm
from unlost.perfil import Perfil

# Lo que dice la carta de cada alérgeno o dieta del perfil, para un plato.
APTO = "apto"           # la carta dice que se puede (sin gluten, vegetariano)
NO_APTO = "no apto"     # la carta dice que lleva algo que no se puede
NO_DICE = "no dice"     # la carta no lo aclara

VERDE, AMARILLO, ROJO, GRIS = "verde", "amarillo", "rojo", "gris"


@dataclass
class Plato:
    nombre: str
    precio: float | None = None      # en la moneda de la carta
    caja: tuple | None = None        # (x0, y0, x1, y1) en la foto
    dice: dict = field(default_factory=dict)   # restricción → APTO, NO_APTO o NO_DICE
    citas: dict = field(default_factory=dict)  # restricción → frase de la carta que lo dice
    color: str | None = None         # lo pone pintar()
    motivo: str = ""


def restricciones(perfil: Perfil) -> list[str]:
    """Lo que hay que mirar en cada plato: sus alergias y su dieta."""
    return list(perfil.alergias) + ([perfil.dieta] if perfil.dieta else [])


def _sin(restriccion: str, perfil: Perfil) -> str:
    # «lleva gluten» para una alergia, «es vegetariana» para la dieta.
    return f"es {restriccion}" if restriccion == perfil.dieta else f"lleva {restriccion}"


def color_del_plato(plato: Plato, perfil: Perfil, cambio: Cambio | None) -> tuple[str, str]:
    """El color y su motivo. Primero la salud (rojo, gris) y después el precio (verde, amarillo)."""
    lo_que_dice = {r: plato.dice.get(r, NO_DICE) for r in restricciones(perfil)}

    no_puede = [r for r, d in lo_que_dice.items() if d == NO_APTO]
    if no_puede:
        r = no_puede[0]
        if r == perfil.dieta:
            return ROJO, f"rojo: la carta dice que no es {r}"
        return ROJO, f"rojo: la carta dice que lleva {r}"

    no_se_sabe = [r for r, d in lo_que_dice.items() if d == NO_DICE]
    if no_se_sabe:
        return GRIS, "gris: la carta no dice si " + " ni si ".join(_sin(r, perfil) for r in no_se_sabe)

    if plato.precio is None:
        return VERDE, "verde: puede comerlo y no tiene precio en la carta"
    if cambio is None:
        return VERDE, "verde: puede comerlo y no sé en qué moneda está el precio"
    convertido = cambio.convertir(plato.precio)
    presupuesto = importe(perfil.presupuesto_plato, perfil.moneda, "es")
    precio = importe(convertido, perfil.moneda, "es")
    if convertido <= perfil.presupuesto_plato:
        return VERDE, f"verde: puede comerlo y {precio} no pasa de {presupuesto}"
    return AMARILLO, f"amarillo: puede comerlo pero {precio} pasa de {presupuesto}"


def pintar(platos: list[Plato], perfil: Perfil, cambio: Cambio | None) -> list[Plato]:
    for plato in platos:
        plato.color, plato.motivo = color_del_plato(plato, perfil, cambio)
    return platos


# Los idiomas de carta que Unlost conoce: los de las preguntas al camarero y las cocinas.
IDIOMAS_CARTA = ("it", "es", "en", "fr", "de", "pt", "zh")

# La pregunta para el camarero, en el idioma de la carta. Fijas, porque son de salud.
PREGUNTAS_CAMARERO = {
    "gluten": {
        "it": "Questo piatto contiene glutine?",
        "es": "¿Este plato lleva gluten?",
        "en": "Does this dish contain gluten?",
        "fr": "Ce plat contient-il du gluten ?",
        "de": "Enthält dieses Gericht Gluten?",
        "pt": "Este prato contém glúten?",
        "zh": "这道菜含有麸质吗？",
    },
    "frutos secos": {
        "it": "Questo piatto contiene frutta a guscio?",
        "es": "¿Este plato lleva frutos secos?",
        "en": "Does this dish contain nuts?",
        "fr": "Ce plat contient-il des fruits à coque ?",
        "de": "Enthält dieses Gericht Nüsse?",
        "pt": "Este prato contém frutos de casca rija?",
        "zh": "这道菜含有坚果吗？",
    },
    "vegetariana": {
        "it": "Questo piatto è vegetariano?",
        "es": "¿Este plato es vegetariano?",
        "en": "Is this dish vegetarian?",
        "fr": "Ce plat est-il végétarien ?",
        "de": "Ist dieses Gericht vegetarisch?",
        "pt": "Este prato é vegetariano?",
        "zh": "这道菜是素食吗？",
    },
}
IDIOMA_POR_DEFECTO = "en"  # si la carta está en un idioma sin plantilla


def preguntas_camarero(plato: Plato, perfil: Perfil, idioma_carta: str) -> list[str]:
    """Una pregunta por cada cosa que la carta no aclara. Sin plantilla, ninguna."""
    preguntas = []
    for r in restricciones(perfil):
        if plato.dice.get(r, NO_DICE) != NO_DICE or r not in PREGUNTAS_CAMARERO:
            continue
        plantillas = PREGUNTAS_CAMARERO[r]
        preguntas.append(plantillas.get(idioma_carta, plantillas[IDIOMA_POR_DEFECTO]))
    return preguntas


# La recomendación hablada, toda escrita por el código.
MAXIMO_RECOMENDADOS = 3  # con su frase entera, los demás verdes solo se cuentan
NOMBRES_EN = {"gluten": "gluten", "frutos secos": "nuts", "vegetariana": "vegetarian"}
# La dieta dicha del plato, no de la persona («es vegetariano»).
DIETA_DEL_PLATO = {"es": {"vegetariana": "vegetariano", "vegana": "vegano"}, "en": {"vegana": "vegan"}}

FRASES = {
    "es": {
        "recomiendo_tipico": "Te recomiendo {nombre}, típico de {pais}: {porque}.",
        "recomiendo": "Te recomiendo {nombre}: {porque}.",
        "sin_alergeno": "no lleva {r}",
        "dieta": "es {r}",
        "segun": " según la carta",
        "cuesta": "cuesta {precio}",
        "y": " y ",
        "numero": "el {n}, {nombre}",
        "y_precio": ", y ",
        "mas": ("Hay 1 más en verde en la foto.", "Hay {n} más en verde en la foto."),
        "ninguno": "No veo ningún plato que la carta deje claro que puedas comer.",
        "caros": (" Hay 1 que puedes comer pero se pasa de tu presupuesto.",
                  " Hay {n} que puedes comer pero se pasan de tu presupuesto."),
        "grises": (" Hay 1 que la carta no aclara y puedes preguntar al camarero.",
                   " Hay {n} que la carta no aclara y puedes preguntar al camarero."),
        "sin_moneda": " No sé en qué moneda están los precios de la carta.",
        "sin_foto": "Para mirar la carta necesito verla. Mírala con las gafas y vuelve a preguntarme.",
        "no_vale": "No veo una carta en la foto. ¿Puedes hacer otra?",
        "camarero": "Confírmalo con el camarero antes de pedir.",
    },
    "en": {
        "recomiendo_tipico": "I recommend {nombre}, a typical {pais} dish: {porque}.",
        "recomiendo": "I recommend {nombre}: {porque}.",
        "sin_alergeno": "it has no {r}",
        "dieta": "it's {r}",
        "segun": " according to the menu",
        "cuesta": "it costs {precio}",
        "y": " and ",
        "numero": "number {n}, {nombre}",
        "y_precio": ", and ",
        "mas": ("There is 1 more in green in the photo.", "There are {n} more in green in the photo."),
        "ninguno": "I can't see any dish that the menu makes clear you can eat.",
        "caros": (" There is 1 you can eat but it goes over your budget.",
                  " There are {n} you can eat but they go over your budget."),
        "grises": (" There is 1 the menu doesn't make clear, and you can ask the waiter.",
                   " There are {n} the menu doesn't make clear, and you can ask the waiter."),
        "sin_moneda": " I don't know which currency the menu prices are in.",
        "sin_foto": "To check the menu I need to see it. Look at it with the glasses and ask me again.",
        "no_vale": "I can't see a menu in the photo. Can you take another one?",
        "camarero": "Check with the waiter before you order.",
    },
}


def _nombre(r: str, idioma: str) -> str:
    return NOMBRES_EN.get(r, r) if idioma == "en" else r


def _porque(plato: Plato, perfil: Perfil, cambio: Cambio | None, moneda: str | None) -> str:
    """«es vegetariano y no lleva gluten según la carta, y cuesta 12 €»."""
    frases = FRASES[perfil.idioma]
    aptos = []
    for r in restricciones(perfil):
        if r == perfil.dieta:
            dieta = DIETA_DEL_PLATO.get(perfil.idioma, {}).get(r, _nombre(r, perfil.idioma))
            aptos.insert(0, frases["dieta"].format(r=dieta))
        else:
            aptos.append(frases["sin_alergeno"].format(r=_nombre(r, perfil.idioma)))
    texto = frases["y"].join(aptos) + frases["segun"] if aptos else ""
    if plato.precio is not None and moneda:
        precio = frases["cuesta"].format(precio=precio_convertido(plato.precio, moneda, cambio, perfil.idioma))
        texto = texto + frases["y_precio"] + precio if texto else precio
    return texto


# La cocina del país del idioma de la carta: para Qwen, y en la voz en español e inglés.
COCINAS = {
    "it": {"cocina": "italiana", "es": "Italia", "en": "Italian"},
    "es": {"cocina": "española", "es": "España", "en": "Spanish"},
    "fr": {"cocina": "francesa", "es": "Francia", "en": "French"},
    "de": {"cocina": "alemana", "es": "Alemania", "en": "German"},
    "pt": {"cocina": "portuguesa", "es": "Portugal", "en": "Portuguese"},
    "zh": {"cocina": "china", "es": "China", "en": "Chinese"},
}


def tipicos_de(platos: list[Plato], tipicos, idioma_carta: str | None) -> set:
    """Los nombres de los verdes que el LLM dice que son típicos de la cocina de
    la carta. Sin idioma de la carta conocido, no se pregunta."""
    verdes = [p for p in platos if p.color == VERDE]
    cocina = COCINAS.get(idioma_carta)
    if not verdes or not cocina:
        return set()
    try:
        return set(tipicos([p.nombre for p in verdes], cocina["cocina"]))
    except Exception:
        return set()  # sin el LLM se recomienda igual, sin decir que es típico


def verdes_en_orden(platos: list[Plato], de_aqui: set) -> list[Plato]:
    """Todos los verdes, primero los típicos y después del más barato al más caro.
    Es el orden de la voz, y el número de cada verde es su puesto en esta lista,
    así que la voz, la foto y la pregunta pendiente usan el mismo."""
    verdes = [p for p in platos if p.color == VERDE]
    return sorted(verdes, key=lambda p: (p.nombre not in de_aqui, p.precio is None, p.precio or 0))


def recomendacion(platos: list[Plato], perfil: Perfil, cambio: Cambio | None, moneda: str | None, tipicos,
                  idioma_carta: str | None = None, de_aqui: set | None = None, numerar: bool = False) -> str:
    """Lo que Unlost dice por voz. tipicos(nombres, cocina) es el LLM y solo dice qué
    platos son típicos de la cocina de la carta, así que la voz nunca nombra un
    ingrediente (criterio 8). Si ya se le preguntó, de_aqui trae su respuesta y no
    se le vuelve a preguntar. Con numerar, cada verde se dice con su número
    («el 1, Carciofi alla giudia») para poder pedir después verlo. Solo los
    MAXIMO_RECOMENDADOS primeros se dicen, y los demás se cuentan."""
    frases = FRASES[perfil.idioma]
    verdes = [p for p in platos if p.color == VERDE]
    if not verdes:
        texto = frases["ninguno"]
        caros = sum(p.color == AMARILLO for p in platos)
        grises = sum(p.color == GRIS for p in platos)
        if caros:
            texto += frases["caros"][caros > 1].format(n=caros)
        if grises:
            texto += frases["grises"][grises > 1].format(n=grises)
        return texto

    cocina = COCINAS.get(idioma_carta)
    if de_aqui is None:
        de_aqui = tipicos_de(platos, tipicos, idioma_carta)

    ordenados = verdes_en_orden(platos, de_aqui)
    dichos = []
    for numero, p in enumerate(ordenados, start=1):
        if numerar:
            dichos.append(frases["numero"].format(n=numero, nombre=p.nombre))
        else:
            dichos.append(p.nombre)
    partes = []
    for i in range(min(MAXIMO_RECOMENDADOS, len(ordenados))):
        p = ordenados[i]
        clave = "recomiendo_tipico" if p.nombre in de_aqui else "recomiendo"
        partes.append(frases[clave].format(nombre=dichos[i], pais=cocina[perfil.idioma] if cocina else "",
                                           porque=_porque(p, perfil, cambio, moneda)))
    # Los demás verdes solo se cuentan: leer 44 platos por voz no lo escucha nadie,
    # y cada uno lleva su número en la foto.
    resto = len(dichos) - MAXIMO_RECOMENDADOS
    if resto > 0:
        partes.append(frases["mas"][resto > 1].format(n=resto))
    return " ".join(partes)


# El LLM de la base, solo para saber qué platos son típicos del destino.

def json_de(texto: str):
    """El JSON de la respuesta del LLM, aunque lo rodee texto. ValueError si no hay."""
    inicios = [i for i in (texto.find("{"), texto.find("[")) if i != -1]
    if not inicios:
        raise ValueError("la respuesta no tiene JSON")
    inicio = min(inicios)
    final = max(texto.rfind("}"), texto.rfind("]"))
    return json.loads(texto[inicio:final + 1])


def preguntar_al_llm(instrucciones: str, contenido: str, maximo_tokens: int = 600):
    """Una respuesta en JSON del LLM de la base, sin muestreo."""
    import torch

    tokenizador, modelo = cargar_llm()
    conversacion = [{"role": "system", "content": instrucciones}, {"role": "user", "content": contenido}]
    texto = tokenizador.apply_chat_template(conversacion, tokenize=False, add_generation_prompt=True)
    ids = tokenizador(texto, return_tensors="pt").input_ids.to(modelo.device)
    with torch.no_grad():
        salida = modelo.generate(ids, max_new_tokens=maximo_tokens, do_sample=False)
    return json_de(tokenizador.decode(salida[0, ids.shape[1]:], skip_special_tokens=True))


def tipicos_con_qwen(nombres: list[str], cocina: str) -> list[str]:
    respuesta = preguntar_al_llm(
        f"Te doy platos de una carta. Di cuáles son platos típicos de la cocina {cocina}. Responde solo con JSON, "
        'una lista con sus nombres tal cual, por ejemplo ["Cacio e pepe"], o [] si no lo es ninguno.',
        "\n".join(nombres),
    )
    return [n for n in respuesta if n in nombres] if isinstance(respuesta, list) else []
