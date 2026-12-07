"""Leer la carta de la foto. El OCR da líneas sueltas con su caja, y aquí se
juntan en platos: por el número del plato si la carta los numera y, si no, por
posición, cada plato hasta su precio."""

import json
import re
from dataclasses import dataclass

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.frases_carta import FRASES_CARTA, entera, sin_acentos
from unlost.clasificador import cargar_llm
from unlost.perfil import Perfil


@dataclass
class Linea:
    texto: str
    caja: tuple          # (x0, y0, x1, y1) en píxeles de la foto
    confianza: float     # de 0 a 1, la que da el OCR


# En mayúsculas, también con letras («16,00 euro»).
MONEDAS = {"€": "EUR", "EUR": "EUR", "EURO": "EUR", "EUROS": "EUR", "£": "GBP", "GBP": "GBP",
           "$": "USD", "USD": "USD", "¥": "JPY", "JPY": "JPY", "CHF": "CHF"}
_SIMBOLO = "|".join(re.escape(s) for s in sorted(MONEDAS, key=len, reverse=True))
# Un precio al final de la línea («12», «12,50 €», «€ 9.5»).
_PRECIO = re.compile(rf"(?:({_SIMBOLO})\s?)?(\d{{1,5}}(?:[.,]\d{{1,2}})?)\s?({_SIMBOLO})?\s*$", re.IGNORECASE)
# El número del plato al principio («3.», «3)», «3 . Carbonara»), seguido de una letra.
_NUMERO = re.compile(r"^\s*(\d{1,3})\s*[.)]?\s+(?=[^\W\d_])")
MINIMO_NUMERADOS = 3  # con menos, no se fía de que la carta esté numerada
CONFIANZA_MINIMA = 0.4  # media del OCR por debajo de la cual la foto no se lee


def precio_de(texto: str) -> tuple[float, str | None] | None:
    """El precio de la línea y su moneda si lleva símbolo, o None."""
    m = _PRECIO.search(texto)
    if not m or (_NUMERO.match(texto) and m.start() == 0):
        return None
    # Detrás de un paréntesis o de «1,» es una lista de alérgenos sin cerrar («{1,3,7,121»).
    if re.search(r"(?:[({\[/]|[\dlI]\s*,)\s*$", texto[:m.start()]):
        return None
    simbolo = m.group(1) or m.group(3)
    return float(m.group(2).replace(",", ".")), MONEDAS[simbolo.upper()] if simbolo else None


def por_que_no_vale(lineas: list[Linea]) -> str | None:
    """Por qué la foto no parece una carta legible, o None si vale."""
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


def _alto(linea: Linea) -> int:
    return linea.caja[3] - linea.caja[1]


def _centro(linea: Linea) -> float:
    return (linea.caja[1] + linea.caja[3]) / 2


def _renglones(lineas: list[Linea]) -> list[list[Linea]]:
    """Las líneas por renglones, de arriba abajo y de izquierda a derecha. Van
    juntas si sus centros distan menos de media altura, porque el OCR deja el
    precio unos píxeles más arriba o más abajo que el nombre."""
    renglones = []
    for linea in sorted(lineas, key=_centro):
        primera = renglones[-1][0] if renglones else None
        if primera and abs(_centro(linea) - _centro(primera)) <= max(_alto(linea), _alto(primera)) / 2:
            renglones[-1].append(linea)
        else:
            renglones.append([linea])
    return [sorted(r, key=lambda l: l.caja[0]) for r in renglones]


def _en_orden(lineas: list[Linea]) -> list[Linea]:
    return [l for renglon in _renglones(lineas) for l in renglon]


def en_renglones(lineas: list[Linea]) -> list[Linea]:
    """Junta los trozos de un renglón a menos de una altura de línea («7» y
    «Tiramisù»). El precio de la derecha o otra columna siguen aparte."""
    juntas = []
    for renglon in _renglones(lineas):
        actual = renglon[0]
        for siguiente in renglon[1:]:
            if siguiente.caja[0] - actual.caja[2] <= max(_alto(actual), _alto(siguiente)):
                largo_a, largo_s = len(actual.texto), len(siguiente.texto)
                actual = Linea(
                    f"{actual.texto} {siguiente.texto}",
                    (min(actual.caja[0], siguiente.caja[0]), min(actual.caja[1], siguiente.caja[1]),
                     max(actual.caja[2], siguiente.caja[2]), max(actual.caja[3], siguiente.caja[3])),
                    (actual.confianza * largo_a + siguiente.confianza * largo_s) / max(largo_a + largo_s, 1),
                )
            else:
                juntas.append(actual)
                actual = siguiente
        juntas.append(actual)
    return juntas


def _plato(grupo: list[Linea]) -> Plato:
    """El nombre es la primera línea con letras, sin número, precio ni alérgenos."""
    con_letras = [l for l in grupo if re.search(r"[^\W\d_]", l.texto)]
    primera = con_letras[0].texto if con_letras else grupo[0].texto
    nombre = sin_listas_de_alergenos(_PRECIO.sub("", _NUMERO.sub("", primera))).strip(" .-–·")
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
    return [_plato(_hasta_el_salto(ordenadas[i:f])) for i, f in zip(inicios, finales)]


def _hasta_el_salto(grupo: list[Linea]) -> list[Linea]:
    """El plato acaba en un hueco de más de una línea. Lo de después son títulos o notas."""
    alto = sorted(_alto(l) for l in grupo)[len(grupo) // 2]
    fondo = grupo[0].caja[3]
    for k, linea in enumerate(grupo[1:], start=1):
        if linea.caja[1] - fondo > alto:
            return grupo[:k]
        fondo = max(fondo, linea.caja[3])
    return grupo


def por_posicion(lineas: list[Linea]) -> list[Plato]:
    """B. De arriba abajo, cada plato acaba en la línea de su precio."""
    platos, grupo = [], []
    for linea in _en_orden(lineas):
        grupo.append(linea)
        if precio_de(linea.texto):
            platos.append(_plato(grupo))
            grupo = []
    return platos


def agrupar_platos(lineas: list[Linea]) -> tuple[list[Plato], str]:
    """Los platos de la carta y con qué método se juntaron (E o B), para el registro."""
    platos = por_numeros(lineas)
    return (platos, "E") if platos else (por_posicion(lineas), "B")


def notas_generales(lineas: list[Linea], platos: list[Plato]) -> list[str]:
    """Las líneas que no son de ningún plato, como «Tutti i piatti sono senza glutine»."""
    return [l.texto for l in lineas if not any(l.texto in p.texto for p in platos)]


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


def leyenda_de_alergenos(lineas: list[Linea], perfil: Perfil) -> dict[str, tuple[int, str]]:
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


# Los modelos de verdad, con el import dentro para probar lo demás sin instalarlos.

IDIOMAS_OCR = ["it", "es", "en", "fr", "de", "pt"]  # alfabeto latino, se pueden juntar
_ocr = None


def lineas_de_easyocr(resultado) -> list[Linea]:
    """EasyOCR da, por línea, sus cuatro esquinas, el texto y la confianza."""
    lineas = []
    for esquinas, texto, confianza in resultado:
        xs, ys = [p[0] for p in esquinas], [p[1] for p in esquinas]
        lineas.append(Linea(texto, (int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))), float(confianza)))
    return lineas


def leer_texto(imagen: str) -> list[Linea]:
    global _ocr
    if _ocr is None:
        import easyocr

        _ocr = easyocr.Reader(IDIOMAS_OCR)
    return lineas_de_easyocr(_ocr.readtext(imagen))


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


def tipicos_con_qwen(nombres: list[str], destino: str) -> list[str]:
    respuesta = preguntar_al_llm(
        f"Te doy platos de una carta. Di cuáles son típicos de {destino}. Responde solo con JSON, "
        'una lista con sus nombres tal cual, por ejemplo ["Cacio e pepe"], o [] si no lo es ninguno.',
        "\n".join(nombres),
    )
    return [n for n in respuesta if n in nombres] if isinstance(respuesta, list) else []
