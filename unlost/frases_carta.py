"""Lo que dice la carta de cada plato, leído con una tabla de frases en seis
idiomas («senza glutine», «contiene glutine», «vegetariano», «carne»)."""

import re
import unicodedata
from functools import lru_cache

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato, restricciones
from unlost.perfil import Perfil

IDIOMAS_FRASES = ("it", "es", "en", "fr", "de", "pt")  # los de las preguntas al camarero

# Por restricción y por idioma. Nombrar una alergia sin negarla es decir que el
# plato la lleva («pistacchio»). «pasta» no va, porque puede ser sin gluten.
FRASES_CARTA = {
    "gluten": {
        "nombres": {  # también la forma del reglamento, la de las leyendas
            "it": ["glutine", "cereali contenenti glutine"],
            "es": ["gluten", "cereales que contienen gluten", "cereales con gluten"],
            "en": ["gluten", "cereals containing gluten"],
            "fr": ["gluten", "céréales contenant du gluten"],
            "de": ["gluten", "glutenhaltiges getreide"],
            "pt": ["glúten", "cereais que contêm glúten"],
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
            "it": ["frutta a guscio", "frutta guscio", "frutta secca", "noci", "noce", "mandorle", "mandorla", "nocciole",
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

# Niegan lo que va detrás («senza glutine», «sin carne»).
NEGACIONES = {
    "it": ["senza", "privo di", "priva di"],
    "es": ["sin"],
    "en": ["without", "free from"],
    "fr": ["sans"],
    "de": ["ohne"],
    "pt": ["sem"],
}
# Un artículo entre la negación y la palabra («sin el gluten»).
_ENTRE = r"(?:(?:il|lo|la|i|gli|le|di|del|della|el|los|las|de|the|of|le|les|du|des|der|die|das|o|os|a|as|do|da)\s+)?"


def sin_acentos(texto: str) -> str:
    """En minúsculas y sin tildes, letra a letra, para que la cita salga del texto original."""
    letras = []
    for c in texto:
        minuscula = c.lower()
        if len(minuscula) != 1:  # alguna letra crece al pasarla a minúscula
            minuscula = c
        letras.append(unicodedata.normalize("NFKD", minuscula)[0])
    return "".join(letras)


def entera(frases) -> str:
    """Cualquiera de las frases como palabra entera, sin tildes y la más larga primero."""
    unicas = sorted({sin_acentos(f) for f in frases}, key=len, reverse=True)
    return r"(?<!\w)(?:" + "|".join(re.escape(f) for f in unicas) + r")(?!\w)"


def _todas(por_idioma: dict) -> list[str]:
    return [f for frases in por_idioma.values() for f in frases]


@lru_cache(maxsize=None)
def _patrones(restriccion: str) -> tuple[re.Pattern | None, re.Pattern | None, re.Pattern | None]:
    """Lo que dice apto, lo que dice no apto y lo que niega una palabra de no apto."""
    fila = FRASES_CARTA[restriccion]
    negacion = entera(_todas(NEGACIONES))
    malas = entera(_todas(fila.get("nombres", {})) + _todas(fila.get("no apto", {})))
    buenas = [entera(_todas(fila["apto"]))] if fila.get("apto") else []
    if fila.get("nombres"):
        nombres = entera(_todas(fila["nombres"]))
        buenas.append(rf"{negacion}\s+{_ENTRE}{nombres}")  # «senza glutine», «sin frutos secos»
    return re.compile("|".join(buenas)), re.compile(malas), re.compile(rf"{negacion}\s+{_ENTRE}{malas}")


def _tapar(texto: str, tramos) -> str:
    """Lo ya leído, cambiado por espacios."""
    for inicio, fin in tramos:
        texto = texto[:inicio] + " " * (fin - inicio) + texto[fin:]
    return texto


def lo_que_dice(texto: str, restriccion: str) -> tuple[str, str]:
    """Lo que dice el texto de una restricción y la frase tal cual. Se apartan
    lo apto y lo negado («pasta senza glutine») y, si queda algo de no apto, gana."""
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
    """El idioma con más frases propias de la tabla («senza glutine» sí, «vegetariano» no), o None."""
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
        cuentas[idioma] = sum(len(re.findall(entera([f]), normal)) for f in propias)
    mejor = max(cuentas.values())
    ganadores = [i for i, n in cuentas.items() if n == mejor]
    return ganadores[0] if mejor > 0 and len(ganadores) == 1 else None


def leer_frases(platos: list[Plato], perfil: Perfil) -> None:
    """Lo que dice cada plato de cada restricción del perfil."""
    for plato in platos:
        for r in restricciones(perfil):
            dice, cita = lo_que_dice(plato.texto, r)
            plato.dice[r] = dice
            if cita:
                plato.citas[r] = cita


# Las notas para todos los platos («Nessun piatto contiene…», «Tutti i piatti sono…»).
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
    return bool(re.search(entera(frases), normal))


def lo_que_dice_la_nota(nota: str, restriccion: str) -> tuple[str, set[int] | None]:
    """Lo que dice la nota para todos y los números que excluye («tranne il n. 7»).
    NO_DICE si tiene una excepción sin números."""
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
    excepcion = re.search(entera(EXCEPCIONES), normal)
    if dice == NO_DICE or not excepcion:
        return dice, None
    excluidos = {int(n) for n in re.findall(r"\d{1,3}", normal[excepcion.end():])}
    return (dice, excluidos) if excluidos else (NO_DICE, None)


def leer_notas(platos: list[Plato], notas: list[str], perfil: Perfil) -> None:
    """Las notas, solo donde el plato no dice nada y sin los platos excluidos."""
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


# La leyenda de alérgenos del Reglamento (UE) 1169/2011 («(1) glutine … (8) frutta guscio»).
_CABECERA_LEYENDA = re.compile(r"allerg|alérg|alerg|1169", re.IGNORECASE)
NUMERO_MAXIMO_ALERGENO = 14  # el reglamento numera 14
# Una entrada de leyenda, «(7) latte» o «7. Latte».
_ENTRADA_CUALQUIERA = re.compile(r"(?:\(\d{1,2}\)|(?<![\d,])\d{1,2}[.)])\s*[^\W\d_]{3,}")


def es_de_la_leyenda(texto: str) -> bool:
    """La cabecera de la leyenda o una línea con dos o más entradas, que no son de ningún plato."""
    return bool(_CABECERA_LEYENDA.search(texto)) or len(_ENTRADA_CUALQUIERA.findall(texto)) >= 2


def _entrada_de_leyenda(alergia: str) -> re.Pattern:
    # Las palabras justo detrás del número, para que «(5) peanuts» no sea «nuts».
    nombres = [f for frases in FRASES_CARTA[alergia]["nombres"].values() for f in frases]
    return re.compile(rf"(?<!\d)\(?(\d{{1,2}})\)?\s*[.):\-–]?\s*{entera(nombres)}")


def leyenda_de_alergenos(lineas: list, perfil: Perfil) -> dict[str, tuple[int, str]]:
    """Para cada alergia del perfil, su número y la entrada tal cual («(1) glutine»)."""
    if not any(_CABECERA_LEYENDA.search(l.texto) for l in lineas):
        return {}
    leyenda = {}
    for alergia in perfil.alergias:
        if "nombres" not in FRASES_CARTA.get(alergia, {}):
            continue
        patron = _entrada_de_leyenda(alergia)
        for linea in lineas:
            m = patron.search(sin_acentos(linea.texto))
            if m and 1 <= int(m.group(1)) <= NUMERO_MAXIMO_ALERGENO:
                leyenda[alergia] = (int(m.group(1)), linea.texto[m.start():m.end()].strip())
                break
    return leyenda


# Los números de alérgenos al lado del plato, «(1, 7, 12)» o «- 3, 7».
_LISTA_ENTRE_PARENTESIS = re.compile(r"\(\s*(\d{1,2}(?:\s*[,.;]\s*\d{1,2})*)\s*\)")
_LISTA_TRAS_GUION = re.compile(r"(?:^|\s)[-–]\s*(\d{1,2}(?:\s*,\s*\d{1,2})*)(?![\d.,])")


def _listas_validas(texto: str):
    # Con un número fuera del 1 al 14 no es una lista («(2pz)», «- 7,00»).
    for patron in (_LISTA_ENTRE_PARENTESIS, _LISTA_TRAS_GUION):
        for m in patron.finditer(texto):
            lista = {int(n) for n in re.findall(r"\d+", m.group(1))}
            if all(1 <= n <= NUMERO_MAXIMO_ALERGENO for n in lista):
                yield m, lista


def sin_listas_de_alergenos(texto: str) -> str:
    """El texto sin «(1, 7)» ni «- 3, 7»."""
    for m, _ in sorted(_listas_validas(texto), key=lambda par: par[0].start(), reverse=True):
        texto = texto[:m.start()] + texto[m.end():]
    return " ".join(texto.split())


def numeros_de_alergenos(texto: str) -> tuple[set[int], str] | None:
    """Los números de alérgenos del plato y las listas tal cual, o None."""
    numeros, listas = set(), []
    for m, lista in sorted(_listas_validas(texto), key=lambda par: par[0].start()):
        numeros |= lista
        listas.append(m.group(0).strip())
    return (numeros, " ".join(listas)) if listas else None


def aplicar_leyenda(platos: list[Plato], leyenda: dict[str, tuple[int, str]]) -> list[Plato]:
    """Con el número de la alergia, no apto. Sin él, apto si nada decía otra
    cosa. Un plato sin números se queda como estaba."""
    for plato in platos:
        del_plato = numeros_de_alergenos(plato.texto)
        if not del_plato:
            continue
        numeros, listas = del_plato
        for alergia, (numero, entrada) in leyenda.items():
            dice = NO_APTO if numero in numeros else APTO
            if dice == NO_APTO or plato.dice.get(alergia, NO_DICE) == NO_DICE:
                plato.dice[alergia], plato.citas[alergia] = dice, f"{listas} · {entrada}"
    return platos
