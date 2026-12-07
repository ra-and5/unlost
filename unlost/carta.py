"""La carta sin sustos. Decide el color de cada plato con lo que pone la carta y
el perfil del viajero. El LLM lee la carta, pero el color lo pone el código, y
lo que la carta no dice no se adivina."""

from dataclasses import dataclass, field

from unlost.cambio import Cambio, importe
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
