"""Leer la carta de la foto. El OCR da líneas sueltas con su caja, y aquí se
juntan en platos: por el número del plato si la carta los numera y, si no, por
posición, cada plato hasta su precio."""

import re
from dataclasses import dataclass

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.frases_carta import sin_listas_de_alergenos
from unlost.perfil import Perfil

# Los 14 alérgenos del Reglamento (UE) 1169/2011, en su orden. El número de
# un plato se traduce siempre con esta tabla, nunca con la leyenda de la foto.
ALERGENOS_REGLAMENTO = {
    1: "gluten", 2: "crustáceos", 3: "huevos", 4: "pescado", 5: "cacahuetes", 6: "soja", 7: "leche",
    8: "frutos de cáscara", 9: "apio", 10: "mostaza", 11: "sésamo", 12: "sulfitos", 13: "altramuces",
    14: "moluscos",
}
# El número de cada alergia del perfil. Los frutos secos son solo el 8.
NUMERO_DE_ALERGIA = {"gluten": 1, "frutos secos": 8}


def numeros_del_reglamento(escrito: str | None) -> tuple[set[int], list[str]]:
    """Los números del 1 al 14 de lo que pone la carta y lo que se ignora
    («4pz, 3, 7» da {3, 7} y ["4pz"])."""
    numeros, ignorados = set(), []
    for trozo in re.split(r"[^\w]+", escrito or ""):
        if trozo.isdigit() and int(trozo) in ALERGENOS_REGLAMENTO:
            numeros.add(int(trozo))
        elif trozo:
            ignorados.append(trozo)
    return numeros, ignorados


def leer_alergenos(plato: Plato, escrito: str | None, perfil: Perfil) -> tuple[set[int], list[str]]:
    """Lo que dicen los números de cada alergia del perfil. Sin ningún número
    válido no se sabe, porque la carta puede no haberlos escrito."""
    numeros, ignorados = numeros_del_reglamento(escrito)
    for alergia in perfil.alergias:
        numero = NUMERO_DE_ALERGIA.get(alergia)
        if not numeros or numero is None:
            plato.dice[alergia] = NO_DICE
            continue
        plato.dice[alergia] = NO_APTO if numero in numeros else APTO
        plato.citas[alergia] = f"{escrito} · {numero} {ALERGENOS_REGLAMENTO[numero]}"
    return numeros, ignorados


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
