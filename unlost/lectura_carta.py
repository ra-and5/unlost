"""Leer la carta de la foto. El OCR da líneas sueltas con su caja, y aquí se
juntan en platos: por el número del plato si la carta los numera, con el LLM si
no, y por posición si la respuesta del LLM no vale."""

import json
import re
from dataclasses import dataclass

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato, restricciones
from unlost.clasificador import cargar_llm
from unlost.frases_carta import nombra_la_restriccion
from unlost.perfil import Perfil


@dataclass
class Linea:
    texto: str
    caja: tuple          # (x0, y0, x1, y1) en píxeles de la foto
    confianza: float     # de 0 a 1, la que da el OCR


MONEDAS = {"€": "EUR", "EUR": "EUR", "£": "GBP", "GBP": "GBP", "$": "USD", "USD": "USD",
           "¥": "JPY", "JPY": "JPY", "CHF": "CHF",
           # Escrita con letras, como «16,00 euro» en muchas cartas italianas.
           "euro": "EUR", "euros": "EUR", "Euro": "EUR", "EURO": "EUR"}
_SIMBOLO = "|".join(re.escape(s) for s in sorted(MONEDAS, key=len, reverse=True))
# Un precio al final de la línea, con el símbolo delante o detrás («12», «12,50 €», «€ 9.5»).
_PRECIO = re.compile(rf"(?:({_SIMBOLO})\s?)?(\d{{1,5}}(?:[.,]\d{{1,2}})?)\s?({_SIMBOLO})?\s*$")
# El número del plato al principio («3.», «3)», «3 Carbonara» o «3 . Carbonara»,
# como lo lee a veces el OCR), seguido de una
# letra, para no confundirlo con una línea que solo tiene el precio («11 €»).
_NUMERO = re.compile(r"^\s*(\d{1,3})\s*[.)]?\s+(?=[^\W\d_])")
MINIMO_NUMERADOS = 3  # con menos, no se fía de que la carta esté numerada
# Por debajo de esta confianza media del OCR, la foto está demasiado borrosa.
# Provisional, se ajusta con las fotos de la demo en Colab.
CONFIANZA_MINIMA = 0.4


def precio_de(texto: str) -> tuple[float, str | None] | None:
    """El precio de la línea y su moneda si lleva símbolo, o None. Un número
    justo detrás de un paréntesis o de otro número con coma no es un precio, es
    una lista de alérgenos que el OCR leyó sin cerrar («{1,3,7,121», «11,6,7»)."""
    m = _PRECIO.search(texto)
    if not m or (_NUMERO.match(texto) and m.start() == 0):
        return None
    # La «l» y la «I» son el «1» que el OCR lee mal («/l,6,71»).
    if re.search(r"(?:[({\[/]|[\dlI]\s*,)\s*$", texto[:m.start()]):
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


def _alto(linea: Linea) -> int:
    return linea.caja[3] - linea.caja[1]


def _centro(linea: Linea) -> float:
    return (linea.caja[1] + linea.caja[3]) / 2


def _renglones(lineas: list[Linea]) -> list[list[Linea]]:
    """Las líneas agrupadas por renglón, de arriba abajo y cada renglón de
    izquierda a derecha. Dos líneas van en el mismo renglón si sus centros
    distan menos de media altura. Ordenar solo por el borde de arriba no vale,
    porque el OCR deja el precio unos píxeles más alto que el nombre del plato
    y lo pondría delante, en el plato anterior."""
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
    """Junta en una línea los trozos del mismo renglón que están cerca, como
    hace el OCR al partir «7» de «Tiramisù al pistacchio» o «cacio» de «e pepe».
    Cerca es a menos de una altura de línea. Un precio alineado a la derecha o
    otra columna quedan más lejos y siguen aparte."""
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
    """Junta las líneas de un plato. El nombre es la primera con letras, sin el
    número ni el precio, y la caja es la unión de las cajas."""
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
    """Un plato numerado acaba donde hay un hueco de más de una línea. Lo que
    viene después hasta el siguiente número son títulos («DOLCI») o notas de la
    carta («Nessun piatto contiene frutta a guscio…»), no el plato."""
    alto = sorted(_alto(l) for l in grupo)[len(grupo) // 2]
    fondo = grupo[0].caja[3]
    for k, linea in enumerate(grupo[1:], start=1):
        if linea.caja[1] - fondo > alto:
            return grupo[:k]
        fondo = max(fondo, linea.caja[3])
    return grupo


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


def por_los_que_preguntar(platos: list[Plato], perfil: Perfil) -> list[Plato]:
    """Los platos cuyo color aún puede cambiar: los que no están ya en rojo y
    tienen algo en «no dice». Por los demás no se pregunta al LLM."""
    buscadas = restricciones(perfil)
    return [p for p in platos
            if not any(p.dice.get(r, NO_DICE) == NO_APTO for r in buscadas)
            and any(p.dice.get(r, NO_DICE) == NO_DICE for r in buscadas)]


def leer_lo_que_dice(platos: list[Plato], notas: list[str], perfil: Perfil, extraer) -> str | None:
    """Completa con el LLM lo que la tabla de frases deja sin aclarar, y
    devuelve el idioma de la carta que dice el LLM (None si no se le pregunta).

    extraer(textos_de_los_platos, restricciones, notas) es el LLM y devuelve
    {"idioma": "it", "platos": [{"gluten": {"dice": "apto", "cita": "senza glutine"}, ...}, ...]}.
    Solo se le pregunta por los platos que aún pueden cambiar de color, y solo
    cuenta en lo que estaba en «no dice». Su cita tiene que estar tal cual en
    ese plato o en una nota general, y nombrar la restricción («glutine»,
    «vegetariano»…). Si no, es «no dice», para que el color no salga de la
    memoria del LLM ni de una cita que habla de otra cosa."""
    buscadas = restricciones(perfil)
    for plato in platos:
        for r in buscadas:
            plato.dice.setdefault(r, NO_DICE)
    preguntados = por_los_que_preguntar(platos, perfil)
    if not preguntados:
        return None
    try:
        respuesta = extraer([p.texto for p in preguntados], buscadas, notas)
        por_plato = respuesta.get("platos", [])
        idioma = respuesta.get("idioma")
    except Exception:
        por_plato, idioma = [], None
    for i, plato in enumerate(preguntados):
        del_llm = por_plato[i] if i < len(por_plato) and isinstance(por_plato[i], dict) else {}
        for r in buscadas:
            if plato.dice[r] != NO_DICE:
                continue
            dato = del_llm.get(r) if isinstance(del_llm.get(r), dict) else {}
            dice, cita = dato.get("dice"), dato.get("cita")
            if dice in (APTO, NO_APTO) and _esta_en(cita, [plato.texto] + notas) and nombra_la_restriccion(cita, r):
                plato.dice[r], plato.citas[r] = dice, cita
    if isinstance(idioma, str) and re.fullmatch(r"[a-z]{2}", idioma.strip().lower()):
        return idioma.strip().lower()
    return None


# La leyenda numerada de alérgenos del Reglamento (UE) 1169/2011, que muchas
# cartas ponen al pie («(1) glutine … (8) frutta guscio»). Cómo se escribe cada
# alergia del perfil en la leyenda. Es vocabulario fijo del reglamento, no
# palabras de un plato, y se amplía con una fila por alergia.
PALABRAS_LEYENDA = {
    "gluten": [
        "cereali contenenti glutine", "glutine",
        "cereales que contienen gluten", "cereales con gluten",
        "cereals containing gluten", "gluten",
        "céréales contenant du gluten",
        "glutenhaltiges getreide",
        "cereais que contêm glúten", "glúten",
    ],
    "frutos secos": [
        "frutta a guscio", "frutta guscio",
        "frutos de cáscara", "frutos secos",
        "tree nuts", "nuts",
        "fruits à coque",
        "schalenfrüchte",
        "frutos de casca rija",
    ],
}
# Hay leyenda si una línea habla de alérgenos o del reglamento.
_CABECERA_LEYENDA = re.compile(r"allerg|alérg|alerg|1169", re.IGNORECASE)
NUMERO_MAXIMO_ALERGENO = 14  # el reglamento numera 14
# Una entrada de leyenda, «(7) latte» o «7. Latte».
_ENTRADA_CUALQUIERA = re.compile(r"(?:\(\d{1,2}\)|(?<![\d,])\d{1,2}[.)])\s*[^\W\d_]{3,}")


def es_de_la_leyenda(texto: str) -> bool:
    """La cabecera de la leyenda o una línea con dos o más entradas. No son de
    ningún plato, y si se juntaran con el último, sus números lo dejarían en rojo."""
    return bool(_CABECERA_LEYENDA.search(texto)) or len(_ENTRADA_CUALQUIERA.findall(texto)) >= 2


def _entrada_de_leyenda(palabras: list[str]) -> re.Pattern:
    # Un número del 1 al 14, con o sin paréntesis o punto, y justo detrás las
    # palabras, para que «(5) peanuts» no cuente como «nuts».
    alternativas = "|".join(re.escape(p) for p in sorted(palabras, key=len, reverse=True))
    return re.compile(rf"(?<!\d)\(?(\d{{1,2}})\)?\s*[.):\-–]?\s*(?:{alternativas})(?!\w)", re.IGNORECASE)


def leyenda_de_alergenos(lineas: list[Linea], perfil: Perfil) -> dict[str, tuple[int, str]]:
    """Para cada alergia del perfil que está en la leyenda de la foto, su número
    y la entrada tal cual («(1) glutine»). Vacío si la foto no trae leyenda."""
    if not any(_CABECERA_LEYENDA.search(l.texto) for l in lineas):
        return {}
    leyenda = {}
    for alergia in perfil.alergias:
        if alergia not in PALABRAS_LEYENDA:
            continue
        patron = _entrada_de_leyenda(PALABRAS_LEYENDA[alergia])
        for linea in lineas:
            m = patron.search(linea.texto)
            if m and 1 <= int(m.group(1)) <= NUMERO_MAXIMO_ALERGENO:
                leyenda[alergia] = (int(m.group(1)), m.group(0).strip())
                break
    return leyenda


# Los números de alérgenos al lado del plato, «(1, 7, 12)» o «- 3, 7».
_LISTA_ENTRE_PARENTESIS = re.compile(r"\(\s*(\d{1,2}(?:\s*[,.;]\s*\d{1,2})*)\s*\)")
_LISTA_TRAS_GUION = re.compile(r"(?:^|\s)[-–]\s*(\d{1,2}(?:\s*,\s*\d{1,2})*)(?![\d.,])")


def _listas_validas(texto: str):
    # Una lista con un número fuera del 1 al 14 no cuenta, y así «(2pz)» o
    # «- 7,00» no pasan por alérgenos.
    for patron in (_LISTA_ENTRE_PARENTESIS, _LISTA_TRAS_GUION):
        for m in patron.finditer(texto):
            lista = {int(n) for n in re.findall(r"\d+", m.group(1))}
            if all(1 <= n <= NUMERO_MAXIMO_ALERGENO for n in lista):
                yield m, lista


def sin_listas_de_alergenos(texto: str) -> str:
    """El texto sin «(1, 7)» ni «- 3, 7», para que no salgan en el nombre del plato."""
    for m, _ in sorted(_listas_validas(texto), key=lambda par: par[0].start(), reverse=True):
        texto = texto[:m.start()] + texto[m.end():]
    return " ".join(texto.split())


def numeros_de_alergenos(texto: str) -> tuple[set[int], str] | None:
    """Los números de alérgenos del plato y las listas tal cual, o None si no
    tiene ninguna."""
    numeros, listas = set(), []
    for m, lista in sorted(_listas_validas(texto), key=lambda par: par[0].start()):
        numeros |= lista
        listas.append(m.group(0).strip())
    return (numeros, " ".join(listas)) if listas else None


def aplicar_leyenda(platos: list[Plato], leyenda: dict[str, tuple[int, str]]) -> list[Plato]:
    """Lo que la leyenda dice de cada plato con números. Con el número de la
    alergia, la lleva (no apto). Sin él, no la lleva (apto), pero solo si nada
    decía lo contrario, porque la salud va primero. Un plato sin números se
    queda como estaba, porque el OCR pudo no leerlos."""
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


# Los modelos de verdad, que solo corren en Colab. Cada uno detrás de una
# función pequeña, y con el import dentro para probar lo demás sin instalarlos.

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
    """El JSON de la respuesta del LLM, aunque lo rodee de texto o de ```json.
    Lanza ValueError si no hay ninguno válido, y quien llama lo trata como fallo."""
    inicios = [i for i in (texto.find("{"), texto.find("[")) if i != -1]
    if not inicios:
        raise ValueError("la respuesta no tiene JSON")
    inicio = min(inicios)
    final = max(texto.rfind("}"), texto.rfind("]"))
    return json.loads(texto[inicio:final + 1])


def preguntar_al_llm(instrucciones: str, contenido: str, maximo_tokens: int = 600):
    """Pide al LLM de la base una respuesta en JSON, sin muestreo para que
    la misma carta dé siempre lo mismo."""
    import torch

    tokenizador, modelo = cargar_llm()
    conversacion = [{"role": "system", "content": instrucciones}, {"role": "user", "content": contenido}]
    texto = tokenizador.apply_chat_template(conversacion, tokenize=False, add_generation_prompt=True)
    ids = tokenizador(texto, return_tensors="pt").input_ids.to(modelo.device)
    with torch.no_grad():
        salida = modelo.generate(ids, max_new_tokens=maximo_tokens, do_sample=False)
    return json_de(tokenizador.decode(salida[0, ids.shape[1]:], skip_special_tokens=True))


def agrupar_con_qwen(textos: list[str]):
    return preguntar_al_llm(
        "Te doy las líneas de la carta de un restaurante, numeradas desde 0. Agrupa "
        "las líneas que forman cada plato (nombre, descripción y precio). Deja fuera "
        "los títulos y las notas. Responde solo con JSON, una lista de listas de "
        "números, por ejemplo [[1, 2], [3], [4, 5]].",
        "\n".join(f"{i}: {t}" for i, t in enumerate(textos)),
    )


def extraer_con_qwen(textos: list[str], buscadas: list[str], notas: list[str] = ()):
    claves = ", ".join(f'"{r}"' for r in buscadas)
    platos = "\n".join(f"{i}: {t}" for i, t in enumerate(textos))
    # Las notas generales («Nessun piatto contiene frutta a guscio, tranne il
    # n. 7») van aparte, porque valen para todos los platos.
    contenido = platos + ("\nNotas generales de la carta:\n" + "\n".join(notas) if notas else "")
    return preguntar_al_llm(
        "Te doy los platos de una carta, numerados desde 0, y sus notas generales. Para cada plato y para "
        f"cada una de estas claves, {claves}, di lo que dice LA CARTA. \"apto\" si la "
        "carta dice que el plato no lo lleva o que es apto (por ejemplo «senza glutine» "
        "o «vegetariano»), \"no apto\" si la carta dice que lo lleva (por ejemplo «con "
        "pancetta» para vegetariana) y \"no dice\" si la carta no lo dice. No uses lo que "
        "sepas del plato. En \"cita\" copia tal cual las palabras de la carta en las que "
        "te apoyas. Una nota general vale para todos los platos que no excluya. "
        "Di también el idioma de la carta con su código de dos letras. "
        'Responde solo con JSON, por ejemplo {"idioma": "it", "platos": '
        '[{"gluten": {"dice": "apto", "cita": "senza glutine"}}]}.',
        contenido,
        maximo_tokens=200 + 60 * len(textos) * len(buscadas),
    )


NOMBRE_IDIOMA = {"es": "español", "en": "inglés"}
# El ejemplo de la línea, en el idioma de la voz, porque Qwen 1.5B copia el
# idioma del ejemplo aunque se le pida otro.
EJEMPLO_LINEA = {"es": "un plato típico de pasta romana", "en": "a typical Roman pasta dish"}


def describir_con_qwen(nombres: list[str], destino: str, idioma: str):
    ejemplo = EJEMPLO_LINEA.get(idioma, EJEMPLO_LINEA["en"])
    return preguntar_al_llm(
        f"Para cada plato, di si es típico de {destino} y escribe una línea corta en "
        f"{NOMBRE_IDIOMA.get(idioma, idioma)} que diga solo qué tipo de plato es y de dónde viene, "
        f"por ejemplo «{ejemplo}». No nombres ningún ingrediente (ni queso, ni pimienta, ni carne, ni "
        "ninguno) ni alérgenos, y no uses «con» ni «with». Responde solo con JSON, por ejemplo "
        f'{{"Cacio e pepe": {{"tipico": true, "linea": "{ejemplo}"}}}}.',
        "\n".join(nombres),
    )
