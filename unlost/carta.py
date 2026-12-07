"""La carta sin sustos. Decide el color de cada plato con lo que pone la carta y
el perfil del viajero. El LLM lee la carta, pero el color lo pone el código, y
lo que la carta no dice no se adivina."""

import re
import unicodedata
from dataclasses import dataclass, field

from unlost.cambio import Cambio, importe, precio_convertido
from unlost.perfil import Perfil

# Lo que dice la carta de cada alérgeno o dieta del perfil, para un plato.
APTO = "apto"           # la carta dice que se puede (sin gluten, vegetariano)
NO_APTO = "no apto"     # la carta dice que lleva algo que no se puede
NO_DICE = "no dice"     # la carta no lo aclara

VERDE, AMARILLO, ROJO, GRIS = "verde", "amarillo", "rojo", "gris"


@dataclass
class Plato:
    nombre: str
    texto: str = ""                  # todas sus líneas de la carta, juntas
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
    """El color del plato y su motivo. Primero la salud y después el precio:
    rojo si la carta dice que no puede, gris si no lo aclara, y si puede,
    verde o amarillo según su presupuesto por plato."""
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


# La pregunta para el camarero cuando la carta no aclara algo, en el idioma de
# la carta. Son frases fijas, porque afectan a la salud y un LLM pequeño puede
# traducirlas mal. Están las restricciones de los perfiles de la demo.
PREGUNTAS_CAMARERO = {
    "gluten": {
        "it": "Questo piatto contiene glutine?",
        "es": "¿Este plato lleva gluten?",
        "en": "Does this dish contain gluten?",
        "fr": "Ce plat contient-il du gluten ?",
        "de": "Enthält dieses Gericht Gluten?",
        "pt": "Este prato contém glúten?",
    },
    "frutos secos": {
        "it": "Questo piatto contiene frutta a guscio?",
        "es": "¿Este plato lleva frutos secos?",
        "en": "Does this dish contain nuts?",
        "fr": "Ce plat contient-il des fruits à coque ?",
        "de": "Enthält dieses Gericht Nüsse?",
        "pt": "Este prato contém frutos de casca rija?",
    },
    "vegetariana": {
        "it": "Questo piatto è vegetariano?",
        "es": "¿Este plato es vegetariano?",
        "en": "Is this dish vegetarian?",
        "fr": "Ce plat est-il végétarien ?",
        "de": "Ist dieses Gericht vegetarisch?",
        "pt": "Este prato é vegetariano?",
    },
}
IDIOMA_POR_DEFECTO = "en"  # si la carta está en un idioma sin plantilla


def preguntas_camarero(plato: Plato, perfil: Perfil, idioma_carta: str) -> list[str]:
    """Una pregunta por cada cosa que la carta no aclara de este plato. Si no
    hay plantilla para esa restricción, no se inventa la pregunta."""
    preguntas = []
    for r in restricciones(perfil):
        if plato.dice.get(r, NO_DICE) != NO_DICE or r not in PREGUNTAS_CAMARERO:
            continue
        plantillas = PREGUNTAS_CAMARERO[r]
        preguntas.append(plantillas.get(idioma_carta, plantillas[IDIOMA_POR_DEFECTO]))
    return preguntas


# La recomendación hablada. El LLM solo dice qué es cada plato y de dónde viene
# (describir); el porqué le va bien lo escribe el código con lo que pone la carta.
MAXIMO_RECOMENDADOS = 3  # con su frase entera, los demás verdes solo se nombran
NOMBRES_EN = {"gluten": "gluten", "frutos secos": "nuts", "vegetariana": "vegetarian"}
# La dieta dicha del plato, no de la persona («es vegetariano»).
DIETA_DEL_PLATO = {"es": {"vegetariana": "vegetariano", "vegana": "vegano"}, "en": {"vegana": "vegan"}}

FRASES = {
    "es": {
        "recomiendo": "Te recomiendo {nombre}, {linea}: {porque}.",
        "recomiendo_sin_linea": "Te recomiendo {nombre}: {porque}.",
        "sin_alergeno": "no lleva {r}",
        "dieta": "es {r}",
        "segun": " según la carta",
        "cuesta": "cuesta {precio}",
        "y": " y ",
        "y_precio": ", y ",
        "tambien": "También puedes pedir {nombres}.",
        "ninguno": "No veo ningún plato que la carta deje claro que puedas comer.",
        "caros": (" Hay 1 que puedes comer pero se pasa de tu presupuesto.",
                  " Hay {n} que puedes comer pero se pasan de tu presupuesto."),
        "grises": (" Hay 1 que la carta no aclara y puedes preguntar al camarero.",
                   " Hay {n} que la carta no aclara y puedes preguntar al camarero."),
        "sin_moneda": " No sé en qué moneda están los precios de la carta.",
        "sin_foto": "Para mirar la carta necesito verla. Mírala con las gafas y vuelve a preguntarme.",
        "no_vale": "No veo una carta en la foto. ¿Puedes hacer otra?",
    },
    "en": {
        "recomiendo": "I recommend {nombre}, {linea}: {porque}.",
        "recomiendo_sin_linea": "I recommend {nombre}: {porque}.",
        "sin_alergeno": "it has no {r}",
        "dieta": "it's {r}",
        "segun": " according to the menu",
        "cuesta": "it costs {precio}",
        "y": " and ",
        "y_precio": ", and ",
        "tambien": "You can also order {nombres}.",
        "ninguno": "I can't see any dish that the menu makes clear you can eat.",
        "caros": (" There is 1 you can eat but it goes over your budget.",
                  " There are {n} you can eat but they go over your budget."),
        "grises": (" There is 1 the menu doesn't make clear, and you can ask the waiter.",
                   " There are {n} the menu doesn't make clear, and you can ask the waiter."),
        "sin_moneda": " I don't know which currency the menu prices are in.",
        "sin_foto": "To check the menu I need to see it. Look at it with the glasses and ask me again.",
        "no_vale": "I can't see a menu in the photo. Can you take another one?",
    },
}


def _nombre(r: str, idioma: str) -> str:
    return NOMBRES_EN.get(r, r) if idioma == "en" else r


def _porque(plato: Plato, perfil: Perfil, cambio: Cambio | None, moneda: str | None) -> str:
    """«es vegetariano y no lleva gluten según la carta, y cuesta 12 €». Sale
    solo de lo que la carta deja claro y del precio, nunca del LLM."""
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


# La línea del LLM solo dice qué es el plato y de dónde viene («un plato típico
# de pasta romana»), nunca con qué está hecho (criterio 8). Va en el idioma del
# perfil, español o inglés, y se añaden los ingredientes italianos que Qwen
# copia del nombre del plato. «con» y «with» delatan una lista de ingredientes
# aunque el ingrediente no esté en la tabla.
INGREDIENTES_LINEA = {
    "es": ["con", "relleno", "rellena", "queso", "quesos", "pimienta", "tomate", "tomates", "huevo", "huevos",
           "nata", "crema", "mantequilla", "aceite", "ajo", "cebolla", "harina", "leche", "carne", "pescado",
           "marisco", "bacalao", "atún", "anchoas", "pollo", "cerdo", "ternera", "cordero", "jamón", "panceta",
           "guanciale", "beicon", "tocino", "chorizo", "salchicha", "setas", "champiñones", "alcachofa",
           "alcachofas", "berenjena", "calabacín", "patata", "patatas", "pecorino", "parmesano", "mozzarella",
           "ricotta", "albahaca", "pistacho", "pistachos", "nueces", "almendras", "avellanas", "chocolate",
           "azúcar", "salsa", "gambas", "mejillones", "almejas", "trufa", "especias", "hierbas"],
    "en": ["with", "filled", "stuffed", "topped", "cheese", "pepper", "tomato", "tomatoes", "egg", "eggs",
           "cream", "butter", "oil", "garlic", "onion", "flour", "milk", "meat", "fish", "seafood", "cod", "tuna",
           "anchovies", "chicken", "pork", "beef", "lamb", "ham", "bacon", "sausage", "mushroom", "mushrooms",
           "artichoke", "artichokes", "aubergine", "eggplant", "zucchini", "courgette", "potato", "potatoes",
           "pecorino", "parmesan", "mozzarella", "ricotta", "basil", "pistachio", "nuts", "almonds", "chocolate",
           "sugar", "sauce", "prawns", "shrimp", "truffle", "spices", "herbs"],
    # El LLM copia a veces palabras italianas del nombre del plato («baccalà»).
    "it": ["formaggio", "pecorino", "parmigiano", "pepe", "pomodoro", "uovo", "uova", "panna", "burro", "olio",
           "aglio", "cipolla", "farina", "latte", "carne", "pesce", "baccalà", "tonno", "acciughe", "alici",
           "guanciale", "pancetta", "prosciutto", "salsiccia", "funghi", "carciofi", "carciofo", "melanzane",
           "zucchine", "patate", "basilico", "pistacchio", "noci", "mandorle", "nocciole", "tartufo", "ragù",
           "sugo", "agnello", "manzo", "maiale", "pollo", "vitello"],
}
# Palabras que delatan el idioma de la línea. La voz habla en el idioma del
# perfil, y Qwen 1.5B a veces copia el idioma del ejemplo del prompt.
PALABRAS_DEL_IDIOMA = {
    "es": {"un", "una", "plato", "típico", "típica", "del", "de", "la", "el", "receta", "clásico", "postre"},
    "en": {"a", "an", "the", "dish", "typical", "from", "of", "classic", "recipe", "dessert"},
}


def en_otro_idioma(linea: str, idioma: str) -> bool:
    """Si la línea tiene más palabras de otro idioma de la voz que del suyo."""
    palabras = re.findall(r"[^\W\d_]+", linea.lower())
    propias = sum(p in PALABRAS_DEL_IDIOMA.get(idioma, set()) for p in palabras)
    return any(sum(p in otras for p in palabras) > propias
               for otro, otras in PALABRAS_DEL_IDIOMA.items() if otro != idioma)


def _plano(texto: str) -> str:
    """En minúsculas y sin tildes, para comparar palabras."""
    return "".join(c for c in unicodedata.normalize("NFKD", texto.lower()) if not unicodedata.combining(c))


def nombra_un_ingrediente(linea: str) -> bool:
    palabras = set(re.findall(r"[^\W\d_]+", _plano(linea)))
    return any(_plano(i) in palabras for lista in INGREDIENTES_LINEA.values() for i in lista)


# Palabras del nombre de un plato que no cuentan al compararlo con la línea.
PALABRAS_VACIAS_NOMBRE = {"alla", "alle", "allo", "agli", "della", "delle", "dello", "degli", "dei", "con",
                          "senza", "nella", "sulla", "sull"}


def _raiz(palabra: str) -> str:
    # «tonnarelli» y «tonnarella» comparten «tonnarell».
    return palabra.rstrip("aeious")


def repite_el_nombre(linea: str, nombre: str) -> bool:
    """Si la línea repite una palabra del nombre del plato, aunque cambie la
    terminación. «un plato típico de tonnarella» para «Tonnarelli cacio e pepe»
    no dice nada que no diga el nombre."""
    del_nombre = {_raiz(p) for p in re.findall(r"[^\W\d_]+", _plano(nombre))
                  if len(p) >= 4 and p not in PALABRAS_VACIAS_NOMBRE}
    return any(_raiz(p) in del_nombre for p in re.findall(r"[^\W\d_]+", _plano(linea)) if len(p) >= 4)


def linea_valida(linea, plato: Plato, perfil: Perfil) -> bool:
    """La línea del LLM solo puede decir qué es el plato y de dónde viene
    (criterio 8). No puede nombrar ingredientes, ni alérgenos ni la dieta del
    perfil, ni repetir lo que la carta cita del plato ni una palabra de su
    nombre, tiene que ser corta y estar en el idioma de la voz. Si no vale, el plato se recomienda sin ella."""
    if not isinstance(linea, str) or not linea.strip() or len(linea) > 100:
        return False
    if nombra_un_ingrediente(linea) or en_otro_idioma(linea, perfil.idioma) or repite_el_nombre(linea, plato.nombre):
        return False
    texto = linea.lower()
    prohibidas = set(restricciones(perfil)) | {NOMBRES_EN.get(r, r) for r in restricciones(perfil)}
    prohibidas |= {cita.lower() for cita in plato.citas.values() if cita}
    return not any(p.lower() in texto for p in prohibidas)


def recomendacion(platos: list[Plato], perfil: Perfil, cambio: Cambio | None, moneda: str | None, describir) -> str:
    """Lo que Unlost dice por voz. describir(nombres, destino, idioma) devuelve,
    por cada nombre, {"tipico": bool, "linea": str}."""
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

    try:
        descripciones = describir([p.nombre for p in verdes], perfil.destino, perfil.idioma)
        if not isinstance(descripciones, dict):
            descripciones = {}
    except Exception:
        descripciones = {}  # sin descripciones se recomienda igual, sin decir que es típico

    def de(p):
        d = descripciones.get(p.nombre)
        return d if isinstance(d, dict) else {}

    # Se dicen todos los verdes, primero los típicos del destino y después los
    # demás del más barato al más caro (los que no tienen precio, al final). Qwen
    # solo ordena, no decide qué se calla, porque se equivoca. Los tres primeros
    # llevan su frase con el porqué y los demás se nombran, para que la voz no se
    # alargue con una carta grande.
    tipicos = [p for p in verdes if de(p).get("tipico") is True]
    otros = sorted((p for p in verdes if p not in tipicos), key=lambda p: (p.precio is None, p.precio or 0))
    ordenados = tipicos + otros
    elegidos, resto = ordenados[:MAXIMO_RECOMENDADOS], ordenados[MAXIMO_RECOMENDADOS:]

    partes = []
    for p in elegidos:
        porque = _porque(p, perfil, cambio, moneda)
        linea = de(p).get("linea") if p in tipicos else None
        if linea_valida(linea, p, perfil):
            partes.append(frases["recomiendo"].format(nombre=p.nombre, linea=linea.strip().rstrip("."), porque=porque))
        else:
            partes.append(frases["recomiendo_sin_linea"].format(nombre=p.nombre, porque=porque))
    if resto:
        nombres = [p.nombre for p in resto]
        lista = nombres[0] if len(nombres) == 1 else ", ".join(nombres[:-1]) + frases["y"] + nombres[-1]
        partes.append(frases["tambien"].format(nombres=lista))
    return " ".join(partes)
