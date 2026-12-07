"""Las frases claras de la carta, leídas por el código. «senza glutine»,
«contiene glutine», «vegetariano» o «carne» dicen lo que lleva un plato sin
necesidad del LLM, que con un modelo pequeño se equivoca. Funciona como la
leyenda de los números: una tabla fija por idioma y reglas en código."""

import re
import unicodedata
from functools import lru_cache

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato, restricciones
from unlost.perfil import Perfil

IDIOMAS_FRASES = ("it", "es", "en", "fr", "de", "pt")  # los de las preguntas al camarero

# Para cada restricción, por idioma. En las alergias, «nombres» son las palabras
# que la nombran, y nombrarla sin negarla es decir que el plato la lleva. Por
# eso en los frutos secos van también los frutos («pistacchio»), pero en el
# gluten no va «pasta», que puede ser sin gluten. En la dieta, «apto» y «no apto»
# son las palabras que lo dicen («vegetariano», o la carne y el pescado).
FRASES_CARTA = {
    "gluten": {
        "nombres": {
            "it": ["glutine"],
            "es": ["gluten"],
            "en": ["gluten"],
            "fr": ["gluten"],
            "de": ["gluten"],
            "pt": ["glúten"],
        },
        "apto": {
            "it": ["adatto ai celiaci", "senza glutine"],
            "es": ["apto para celíacos", "sin gluten"],
            "en": ["gluten free", "gluten-free"],
            "fr": ["sans gluten"],
            "de": ["glutenfrei"],
            "pt": ["sem glúten"],
        },
    },
    "frutos secos": {
        "nombres": {
            "it": ["frutta a guscio", "frutta secca", "noci", "noce", "mandorle", "mandorla", "nocciole",
                   "nocciola", "pistacchio", "pistacchi", "anacardi"],
            "es": ["frutos secos", "frutos de cáscara", "nueces", "nuez", "almendras", "almendra",
                   "avellanas", "avellana", "pistachos", "pistacho", "anacardos"],
            "en": ["tree nuts", "nuts", "walnuts", "walnut", "almonds", "almond", "hazelnuts", "hazelnut",
                   "pistachios", "pistachio", "cashews", "pecans"],
            "fr": ["fruits à coque", "noix", "amandes", "amande", "noisettes", "noisette", "pistaches", "pistache"],
            "de": ["schalenfrüchte", "nüsse", "walnüsse", "mandeln", "mandel", "haselnüsse", "pistazien", "pistazie"],
            "pt": ["frutos de casca rija", "frutos secos", "nozes", "amêndoas", "amêndoa", "avelãs", "pistácios",
                   "pistácio", "caju"],
        },
        "apto": {
            "en": ["nut free", "nut-free"],
            "de": ["nussfrei"],
        },
    },
    "vegetariana": {
        "apto": {
            "it": ["vegetariano", "vegetariana", "vegano", "vegana"],
            "es": ["vegetariano", "vegetariana", "vegano", "vegana"],
            "en": ["vegetarian", "vegan"],
            "fr": ["végétarien", "végétarienne", "végétalien", "végan"],
            "de": ["vegetarisch", "vegan"],
            "pt": ["vegetariano", "vegetariana", "vegano", "vegana"],
        },
        "no apto": {
            "it": ["carne", "pesce", "guanciale", "pancetta", "prosciutto", "salame", "salsiccia", "speck",
                   "bresaola", "agnello", "abbacchio", "manzo", "maiale", "pollo", "vitello", "vitella", "tonno",
                   "acciughe", "alici", "baccalà", "salmone", "gamberi", "cozze", "frutti di mare", "ragù"],
            "es": ["carne", "pescado", "jamón", "chorizo", "pollo", "cerdo", "ternera", "cordero", "atún",
                   "anchoas", "bacalao", "salmón", "gambas", "marisco", "beicon", "panceta"],
            "en": ["meat", "fish", "beef", "pork", "chicken", "lamb", "ham", "bacon", "sausage", "tuna",
                   "anchovies", "anchovy", "salmon", "veal", "prawns", "shrimp", "seafood"],
            "fr": ["viande", "poisson", "jambon", "poulet", "porc", "bœuf", "boeuf", "agneau", "lardons",
                   "saucisse", "thon", "anchois", "saumon", "veau", "crevettes", "fruits de mer"],
            "de": ["fleisch", "fisch", "schinken", "huhn", "hähnchen", "schwein", "rind", "lamm", "speck",
                   "wurst", "thunfisch", "sardellen", "lachs", "garnelen"],
            "pt": ["carne", "peixe", "presunto", "frango", "porco", "vaca", "cordeiro", "bacalhau", "atum",
                   "chouriço", "anchovas", "salmão", "camarão", "marisco"],
        },
    },
}

# Lo que niega lo que viene justo detrás («senza glutine», «sin carne»).
NEGACIONES = {
    "it": ["senza", "privo di", "priva di"],
    "es": ["sin"],
    "en": ["without", "free from"],
    "fr": ["sans"],
    "de": ["ohne"],
    "pt": ["sem"],
}
# Un artículo o una preposición entre la negación y la palabra («sin el gluten»).
_ENTRE = r"(?:(?:il|lo|la|i|gli|le|di|del|della|el|los|las|de|the|of|le|les|du|des|der|die|das|o|os|a|as|do|da)\s+)?"


def sin_acentos(texto: str) -> str:
    """En minúsculas y sin tildes, letra a letra, para que las posiciones sigan
    siendo las del texto original y la cita salga tal cual. El OCR se come a
    menudo las tildes («baccala»)."""
    letras = []
    for c in texto:
        minuscula = c.lower()
        if len(minuscula) != 1:  # alguna letra crece al pasarla a minúscula
            minuscula = c
        letras.append(unicodedata.normalize("NFKD", minuscula)[0])
    return "".join(letras)


def _alternativas(frases) -> str:
    unicas = sorted({sin_acentos(f) for f in frases}, key=len, reverse=True)
    return "|".join(re.escape(f) for f in unicas)


def _todas(por_idioma: dict) -> list[str]:
    return [f for frases in por_idioma.values() for f in frases]


@lru_cache(maxsize=None)
def _patrones(restriccion: str) -> tuple[re.Pattern | None, re.Pattern | None, re.Pattern | None]:
    """Lo que dice apto, lo que dice no apto y lo que niega una palabra de no apto."""
    fila = FRASES_CARTA[restriccion]
    negacion = _alternativas(_todas(NEGACIONES))
    malas = _todas(fila.get("nombres", {})) + _todas(fila.get("no apto", {}))
    buenas = [rf"(?<!\w)(?:{_alternativas(_todas(fila['apto']))})(?!\w)"] if fila.get("apto") else []
    if fila.get("nombres"):
        nombres = _alternativas(_todas(fila["nombres"]))
        buenas.append(rf"(?<!\w)(?:{negacion})\s+{_ENTRE}(?:{nombres})(?!\w)")  # «senza glutine»
        buenas.append(rf"(?<!\w)(?:{nombres})[\s-]?(?:free|frei)(?!\w)")       # «gluten free»
    apto = re.compile("|".join(buenas)) if buenas else None
    no_apto = re.compile(rf"(?<!\w)(?:{_alternativas(malas)})(?!\w)") if malas else None
    negada = re.compile(rf"(?<!\w)(?:{negacion})\s+{_ENTRE}(?:{_alternativas(malas)})(?!\w)") if malas else None
    return apto, no_apto, negada


def _tapar(texto: str, tramos) -> str:
    """Cambia por espacios lo que ya se ha leído, sin mover las posiciones."""
    for inicio, fin in tramos:
        texto = texto[:inicio] + " " * (fin - inicio) + texto[fin:]
    return texto


def lo_que_dice(texto: str, restriccion: str) -> tuple[str, str]:
    """Lo que dice el texto de una restricción y la frase tal cual, o NO_DICE.
    Primero se apartan las frases de apto y lo negado, para que «pasta senza
    glutine» o «senza carne» no se lean como que lo lleva. Si queda una frase de
    no apto, gana, porque la salud va primero."""
    if restriccion not in FRASES_CARTA:
        return NO_DICE, ""
    apto, no_apto, negada = _patrones(restriccion)
    normal = sin_acentos(texto)
    aptos = [m.span() for m in apto.finditer(normal)] if apto else []
    negados = [m.span() for m in negada.finditer(normal)] if negada else []
    if no_apto and (m := no_apto.search(_tapar(normal, aptos + negados))):
        return NO_APTO, texto[m.start():m.end()]
    if aptos:
        inicio, fin = aptos[0]
        return APTO, texto[inicio:fin]
    return NO_DICE, ""


def idioma_de_las_frases(textos: list[str]) -> str | None:
    """El idioma con más frases de la tabla que no comparte con otro idioma.
    «vegetariano» es italiano, español y portugués y no desempata, «senza
    glutine» solo italiano. None si no hay ninguna o hay empate."""
    por_idioma = {i: set() for i in IDIOMAS_FRASES}
    for fila in FRASES_CARTA.values():
        for tipo in fila.values():
            for idioma, frases in tipo.items():
                por_idioma[idioma] |= {sin_acentos(f) for f in frases}
    for idioma, frases in NEGACIONES.items():
        por_idioma[idioma] |= {sin_acentos(f) for f in frases}
    normal = sin_acentos(" ".join(textos))
    cuentas = {}
    for idioma, frases in por_idioma.items():
        propias = [f for f in frases if not any(f in otras for i, otras in por_idioma.items() if i != idioma)]
        cuentas[idioma] = sum(len(re.findall(rf"(?<!\w){re.escape(f)}(?!\w)", normal)) for f in propias)
    mejor = max(cuentas.values())
    ganadores = [i for i, n in cuentas.items() if n == mejor]
    return ganadores[0] if mejor > 0 and len(ganadores) == 1 else None


def leer_frases(platos: list[Plato], perfil: Perfil) -> None:
    """Rellena lo que dice la carta de cada plato con la tabla, y «no dice» en
    lo que la tabla no encuentra."""
    for plato in platos:
        for r in restricciones(perfil):
            dice, cita = lo_que_dice(plato.texto, r)
            plato.dice[r] = dice
            if cita:
                plato.citas[r] = cita


# Las notas que valen para todos los platos. «ninguno» niega lo que nombra
# («Nessun piatto contiene frutta a guscio»), «todos» dice lo que sigue
# («Tutti i piatti sono senza glutine»).
NOTAS_DE_TODOS = {
    "ninguno": ["nessun piatto", "nessuno dei piatti", "ningún plato", "ninguno de los platos", "no dish",
                "no dishes", "none of the dishes", "none of our dishes", "aucun plat", "kein gericht",
                "keine gerichte", "nenhum prato"],
    "todos": ["tutti i piatti", "tutti i nostri piatti", "todos los platos", "todos nuestros platos", "all dishes",
              "all our dishes", "all of our dishes", "tous les plats", "tous nos plats", "alle gerichte",
              "alle speisen", "todos os pratos", "todos os nossos pratos"],
}
EXCEPCIONES = ["tranne", "eccetto", "ad eccezione", "except", "excepto", "salvo", "sauf", "außer", "ausser", "exceto"]
_NUMERO_DEL_PLATO = re.compile(r"\s*(\d{1,3})(?!\d)")


def _contiene(normal: str, frases: list[str]) -> bool:
    return bool(re.search(rf"(?<!\w)(?:{_alternativas(frases)})(?!\w)", normal))


def lo_que_dice_la_nota(nota: str, restriccion: str) -> tuple[str, set[int] | None]:
    """Lo que dice una nota general de una restricción para todos los platos,
    y los números de los platos que excluye (None si no excluye ninguno).
    NO_DICE si la nota no habla de todos, o si tiene una excepción y no se lee
    a qué platos excluye."""
    if restriccion not in FRASES_CARTA:
        return NO_DICE, None
    normal = sin_acentos(nota)
    if _contiene(normal, NOTAS_DE_TODOS["ninguno"]):
        _, no_apto, _ = _patrones(restriccion)
        dice = APTO if no_apto and no_apto.search(normal) else NO_DICE
    elif _contiene(normal, NOTAS_DE_TODOS["todos"]):
        dice, _ = lo_que_dice(nota, restriccion)
    else:
        return NO_DICE, None
    excepcion = re.search(rf"(?<!\w)(?:{_alternativas(EXCEPCIONES)})(?!\w)", normal)
    if dice == NO_DICE or not excepcion:
        return dice, None
    excluidos = {int(n) for n in re.findall(r"\d{1,3}", normal[excepcion.end():])}
    return (dice, excluidos) if excluidos else (NO_DICE, None)


def leer_notas(platos: list[Plato], notas: list[str], perfil: Perfil) -> None:
    """Lo que dicen las notas generales, solo en lo que el plato no aclara. Un
    plato excluido por la nota, o sin número cuando la nota excluye por número,
    se queda como estaba."""
    for r in restricciones(perfil):
        for nota in notas:
            dice, excluidos = lo_que_dice_la_nota(nota, r)
            if dice == NO_DICE:
                continue
            for plato in platos:
                numero = _NUMERO_DEL_PLATO.match(plato.texto)
                if excluidos is not None and (not numero or int(numero.group(1)) in excluidos):
                    continue
                if plato.dice.get(r, NO_DICE) == NO_DICE:
                    plato.dice[r], plato.citas[r] = dice, nota


def nombra_la_restriccion(cita: str, restriccion: str) -> bool:
    """Si la cita nombra la restricción con alguna palabra de la tabla. Es lo
    que se pide a una cita del LLM, para que no cuele «Trattoria Unlost» como
    cita del gluten. Una restricción sin fila en la tabla no se puede comprobar
    y se acepta, como antes de la tabla."""
    if restriccion not in FRASES_CARTA:
        return True
    palabras = [f for tipo in FRASES_CARTA[restriccion].values() for f in _todas(tipo)]
    return _contiene(sin_acentos(cita), palabras)
