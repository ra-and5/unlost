"""Leer la carta de la foto. El OCR da líneas sueltas con su caja, y aquí se
juntan en platos: por el número del plato si la carta los numera, con el LLM si
no, y por posición si la respuesta del LLM no vale."""

import re
from dataclasses import dataclass

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato, restricciones
from unlost.perfil import Perfil


@dataclass
class Linea:
    texto: str
    caja: tuple          # (x0, y0, x1, y1) en píxeles de la foto
    confianza: float     # de 0 a 1, la que da el OCR


MONEDAS = {"€": "EUR", "EUR": "EUR", "£": "GBP", "GBP": "GBP", "$": "USD", "USD": "USD",
           "¥": "JPY", "JPY": "JPY", "CHF": "CHF"}
_SIMBOLO = "|".join(re.escape(s) for s in sorted(MONEDAS, key=len, reverse=True))
# Un precio al final de la línea, con el símbolo delante o detrás («12», «12,50 €», «€ 9.5»).
_PRECIO = re.compile(rf"(?:({_SIMBOLO})\s?)?(\d{{1,5}}(?:[.,]\d{{1,2}})?)\s?({_SIMBOLO})?\s*$")
# El número del plato al principio («3.», «3)», «3 Carbonara»), seguido de una
# letra, para no confundirlo con una línea que solo tiene el precio («11 €»).
_NUMERO = re.compile(r"^\s*(\d{1,3})[.)]?\s+(?=[^\W\d_])")
MINIMO_NUMERADOS = 3  # con menos, no se fía de que la carta esté numerada
# Por debajo de esta confianza media del OCR, la foto está demasiado borrosa.
# Provisional, se ajusta con las fotos de la demo en Colab.
CONFIANZA_MINIMA = 0.4


def precio_de(texto: str) -> tuple[float, str | None] | None:
    """El precio de la línea y su moneda si lleva símbolo, o None."""
    m = _PRECIO.search(texto)
    if not m or (_NUMERO.match(texto) and m.start() == 0):
        return None
    simbolo = m.group(1) or m.group(3)
    return float(m.group(2).replace(",", ".")), MONEDAS.get(simbolo) if simbolo else None



def por_que_no_vale(lineas: list[Linea]) -> str | None:
    """El motivo por el que la foto no parece una carta legible, o None si vale.
    Una carta tiene precios, y un cartel del metro o una foto movida no."""
    if not lineas:
        return "el OCR no leyó ningún texto"
    media = sum(l.confianza for l in lineas) / len(lineas)
    if media < CONFIANZA_MINIMA:
        return f"el OCR leyó con confianza media {media:.2f}, por debajo de {CONFIANZA_MINIMA}"
    if not any(precio_de(l.texto) for l in lineas):
        return "el OCR no leyó ningún precio"
    return None


def moneda_de_la_carta(lineas: list[Linea]) -> str | None:
    """La moneda que más sale junto a los precios, o None si no pone ninguna."""
    monedas = [p[1] for l in lineas if (p := precio_de(l.texto)) and p[1]]
    return max(set(monedas), key=monedas.count) if monedas else None


def _en_orden(lineas: list[Linea]) -> list[Linea]:
    return sorted(lineas, key=lambda l: (l.caja[1], l.caja[0]))


def _plato(grupo: list[Linea]) -> Plato:
    """Junta las líneas de un plato. El nombre es la primera con letras, sin el
    número ni el precio, y la caja es la unión de las cajas."""
    con_letras = [l for l in grupo if re.search(r"[^\W\d_]", l.texto)]
    primera = con_letras[0].texto if con_letras else grupo[0].texto
    nombre = _PRECIO.sub("", _NUMERO.sub("", primera)).strip(" .-–·")
    precios = [p for l in grupo if (p := precio_de(l.texto))]
    caja = (min(l.caja[0] for l in grupo), min(l.caja[1] for l in grupo),
            max(l.caja[2] for l in grupo), max(l.caja[3] for l in grupo))
    return Plato(nombre, texto=" ".join(l.texto for l in grupo), precio=precios[-1][0] if precios else None, caja=caja)


def por_numeros(lineas: list[Linea]) -> list[Plato] | None:
    """E. Si la carta numera los platos, cada uno va de su número al siguiente."""
    ordenadas = _en_orden(lineas)
    inicios = [i for i, l in enumerate(ordenadas) if _NUMERO.match(l.texto)]
    if len(inicios) < MINIMO_NUMERADOS:
        return None
    numeros = [int(_NUMERO.match(ordenadas[i].texto).group(1)) for i in inicios]
    if numeros != sorted(numeros):
        return None  # no van en orden, así que no son números de plato
    finales = inicios[1:] + [len(ordenadas)]
    return [_plato(ordenadas[i:f]) for i, f in zip(inicios, finales)]


def con_el_llm(lineas: list[Linea], agrupar) -> list[Plato] | None:
    """A. El LLM recibe las líneas numeradas y devuelve qué líneas forman cada
    plato. None si la respuesta no vale: no es una lista de listas de números
    válidos, repite una línea o deja fuera una línea con precio."""
    ordenadas = _en_orden(lineas)
    try:
        grupos = agrupar([l.texto for l in ordenadas])
    except Exception:
        return None
    if not isinstance(grupos, list) or not grupos:
        return None
    vistas = []
    for grupo in grupos:
        if not isinstance(grupo, list) or not grupo:
            return None
        for i in grupo:
            if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(ordenadas):
                return None
        vistas += grupo
    if len(vistas) != len(set(vistas)):
        return None
    con_precio = {i for i, l in enumerate(ordenadas) if precio_de(l.texto)}
    if not con_precio <= set(vistas):
        return None
    return [_plato([ordenadas[i] for i in sorted(grupo)]) for grupo in grupos]


def por_posicion(lineas: list[Linea]) -> list[Plato]:
    """B. De arriba abajo, cada plato acaba en la línea de su precio."""
    platos, grupo = [], []
    for linea in _en_orden(lineas):
        grupo.append(linea)
        if precio_de(linea.texto):
            platos.append(_plato(grupo))
            grupo = []
    return platos


def agrupar_platos(lineas: list[Linea], agrupar=None) -> tuple[list[Plato], str]:
    """Los platos de la carta y con qué método se juntaron (E, A o B), para el registro."""
    platos = por_numeros(lineas)
    if platos:
        return platos, "E"
    if agrupar is not None:
        platos = con_el_llm(lineas, agrupar)
        if platos:
            return platos, "A"
    return por_posicion(lineas), "B"


def notas_generales(lineas: list[Linea], platos: list[Plato]) -> list[str]:
    """Las líneas que no son de ningún plato, como «Tutti i piatti sono senza glutine»."""
    return [l.texto for l in lineas if not any(l.texto in p.texto for p in platos)]


def _esta_en(cita, textos: list[str]) -> bool:
    return isinstance(cita, str) and bool(cita.strip()) and any(cita.casefold() in t.casefold() for t in textos)


def leer_lo_que_dice(platos: list[Plato], notas: list[str], perfil: Perfil, extraer) -> str | None:
    """Rellena, para cada plato, lo que la carta dice de cada alérgeno y de la
    dieta del perfil, y devuelve el idioma de la carta.

    extraer(textos_de_los_platos, restricciones) es el LLM y devuelve
    {"idioma": "it", "platos": [{"gluten": {"dice": "apto", "cita": "senza glutine"}, ...}, ...]}.
    Solo cuenta lo que cita tal cual de ese plato o de una nota general de la
    carta. Si no, es «no dice», para que el color no salga de la memoria del LLM."""
    buscadas = restricciones(perfil)
    try:
        respuesta = extraer([p.texto for p in platos], buscadas)
        por_plato = respuesta.get("platos", [])
        idioma = respuesta.get("idioma")
    except Exception:
        por_plato, idioma = [], None
    for i, plato in enumerate(platos):
        del_llm = por_plato[i] if i < len(por_plato) and isinstance(por_plato[i], dict) else {}
        for r in buscadas:
            dato = del_llm.get(r) if isinstance(del_llm.get(r), dict) else {}
            dice, cita = dato.get("dice"), dato.get("cita")
            if dice in (APTO, NO_APTO) and _esta_en(cita, [plato.texto] + notas):
                plato.dice[r], plato.citas[r] = dice, cita
            else:
                plato.dice[r] = NO_DICE
    if isinstance(idioma, str) and re.fullmatch(r"[a-z]{2}", idioma.strip().lower()):
        return idioma.strip().lower()
    return None
