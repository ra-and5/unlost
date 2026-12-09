"""Leer la carta de la foto. El OCR da líneas sueltas con su caja, y aquí se
juntan en platos: por el número del plato si la carta los numera y, si no, por
posición, cada plato hasta su precio."""

import json
import re
import unicodedata
from dataclasses import dataclass

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato, json_de
from unlost.frases_carta import IDIOMAS_FRASES, sin_listas_de_alergenos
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


def _sin_tildes(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()


def leer_dieta(plato: Plato, descripcion: str | None, vegetariano: str | None, ingrediente: str | None,
               perfil: Perfil) -> bool | None:
    """Lo que dice el modelo de si el plato es vegetariano. Su «no» solo cuenta
    si el ingrediente que lo decide está escrito en el plato. Su «sí» no se
    puede comprobar y se acepta. Devuelve si el ingrediente estaba, o None."""
    if perfil.dieta is None:
        return None
    plato.dice[perfil.dieta] = NO_DICE
    if perfil.dieta != "vegetariana":
        return None  # solo se pregunta por la vegetariana, la de la demo
    if vegetariano == "sí":
        plato.dice[perfil.dieta] = APTO
        plato.citas[perfil.dieta] = "vegetariano según Qwen3-VL"
    elif vegetariano == "no":
        esta = bool(ingrediente) and _sin_tildes(ingrediente.strip()) in _sin_tildes(f"{plato.nombre} {descripcion or ''}")
        if esta:
            plato.dice[perfil.dieta] = NO_APTO
            plato.citas[perfil.dieta] = ingrediente.strip()
        return esta
    return None


def caja_en_pixeles(caja, ancho: int, alto: int) -> tuple[int, int, int, int] | None:
    """La caja del modelo, de 0 a 1000, en píxeles de la foto, recortada a sus
    bordes. None si no son 4 números o si está al revés."""
    if not isinstance(caja, list) or len(caja) != 4 or not all(
            isinstance(v, (int, float)) and not isinstance(v, bool) for v in caja):
        return None
    x0, y0, x1, y1 = (round(min(max(v, 0), 1000) * lado / 1000) for v, lado in zip(caja, (ancho, alto, ancho, alto)))
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


@dataclass
class Lectura:
    """Lo que sale de la respuesta del modelo, ya decidido por el código."""
    platos: list[Plato]
    detalles: list[dict]       # por plato, lo que va al registro
    idioma: str | None         # uno de IDIOMAS_FRASES, o None
    moneda: str | None         # código ISO, o None
    no_vale: str | None        # por qué la foto no vale, o None
    cortada: bool = False      # la respuesta llegó al máximo de tokens


def _respuesta_cortada(texto: str) -> dict | None:
    """Si el JSON se cortó, el idioma, la moneda y los platos que llegaron
    enteros. None si ni siquiera empieza la lista de platos."""
    inicio = re.search(r'"platos"\s*:\s*\[', texto)
    if not inicio:
        return None
    datos = {clave: json.loads(m.group(1)) for clave in ("idioma", "moneda")
             if (m := re.search(rf'"{clave}"\s*:\s*("(?:[^"\\]|\\.)*")', texto[:inicio.start()]))}
    datos["platos"], lector, i = [], json.JSONDecoder(), inicio.end()
    while True:
        while i < len(texto) and texto[i] in " \t\r\n,":
            i += 1
        try:
            plato, i = lector.raw_decode(texto, i)
        except ValueError:
            return datos  # el plato cortado no entra
        datos["platos"].append(plato)


def _precio(valor) -> float | None:
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return float(valor)
    try:
        return float(str(valor).replace("€", "").replace(",", ".").strip())
    except ValueError:
        return None


def platos_de_la_respuesta(texto: str, perfil: Perfil, ancho: int, alto: int) -> Lectura:
    """Del texto del modelo a platos con lo que dice cada uno, la moneda, el
    idioma y, si la foto no vale, por qué."""
    cortada = False
    try:
        datos = json_de(texto)
    except ValueError:
        datos, cortada = _respuesta_cortada(texto), True
        if datos is None:
            return Lectura([], [], None, None, "la respuesta del modelo no es JSON")
    if not isinstance(datos, dict) or not isinstance(datos.get("platos"), list):
        return Lectura([], [], None, None, "la respuesta del modelo no tiene una lista de platos")

    platos, detalles = [], []
    for crudo in datos["platos"]:
        if not isinstance(crudo, dict) or not str(crudo.get("nombre") or "").strip():
            continue
        plato = Plato(str(crudo["nombre"]).strip(), precio=_precio(crudo.get("precio")),
                      caja=caja_en_pixeles(crudo.get("bbox_2d"), ancho, alto))
        descripcion = str(crudo.get("descripcion") or "")
        plato.texto = f"{plato.nombre} {descripcion}".strip()
        escrito = str(crudo.get("alergenos") or "")
        numeros, ignorados = leer_alergenos(plato, escrito, perfil)
        esta = leer_dieta(plato, descripcion, crudo.get("vegetariano"), crudo.get("ingrediente"), perfil)
        platos.append(plato)
        detalles.append({"alergenos_escritos": escrito or None, "alergenos": sorted(numeros), "ignorados": ignorados,
                         "vegetariano": crudo.get("vegetariano"), "ingrediente": crudo.get("ingrediente"),
                         "ingrediente_en_el_plato": esta, "caja": plato.caja})

    idioma = str(datos.get("idioma") or "").lower()
    moneda = MONEDAS.get(str(datos.get("moneda") or "").strip().upper())
    no_vale = None
    if not platos:
        no_vale = "el modelo no encontró ningún plato"
    elif all(p.precio is None for p in platos):
        no_vale = "el modelo no encontró ningún plato con precio"
    return Lectura(platos, detalles, idioma if idioma in IDIOMAS_FRASES else None, moneda, no_vale, cortada)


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


# Qwen3-VL, con el import dentro para probar lo demás sin instalarlo. Ocupa
# unos 9 GB en float16, así que se carga para cada carta y se libera al acabar.

MODELO_CARTA = "Qwen/Qwen3-VL-4B-Instruct"
MAXIMO_TOKENS_CARTA = 6000
INSTRUCCIONES = """Lee la carta de esta foto. Responde solo con JSON, con este formato:
{"idioma": "it", "moneda": "€", "platos": [{"nombre": "...", "precio": 12.5, "alergenos": "1, 7",
"descripcion": "...", "vegetariano": "sí", "ingrediente": null, "bbox_2d": [x0, y0, x1, y1]}]}
- idioma: el código de dos letras del idioma de la carta. moneda: el símbolo o el código de sus precios.
- Un elemento por plato, en el orden de la carta. Si el precio está una vez para toda la sección, repítelo en cada plato.
- alergenos: copia los números o códigos de alérgenos tal como están escritos junto al plato, sin traducirlos y sin usar la leyenda. Si no hay, null.
- descripcion: lo que pone la carta debajo o al lado del nombre, copiado tal cual, o null.
- vegetariano: "sí", "no" o "no dice". Si es "no", en ingrediente copia la palabra de la carta que lo decide (por ejemplo "guanciale"); si no, null.
- bbox_2d: la caja del plato entero (nombre, descripción y precio) en coordenadas de 0 a 1000.
- Si la foto no es una carta, responde {"platos": []}."""


def leer_con_qwen_vl(foto: str) -> tuple[str, dict]:
    """El texto que escribe Qwen3-VL con la foto y los segundos de carga y de lectura."""
    import gc
    import time

    import torch
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor

    modelo = procesador = None
    try:
        inicio = time.perf_counter()
        procesador = AutoProcessor.from_pretrained(MODELO_CARTA)
        modelo = AutoModelForImageTextToText.from_pretrained(MODELO_CARTA, dtype=torch.float16, device_map="cuda")
        cargado = time.perf_counter()
        imagen = Image.open(foto).convert("RGB")
        mensajes = [{"role": "user", "content": [{"type": "image", "image": imagen}, {"type": "text", "text": INSTRUCCIONES}]}]
        entrada = procesador.apply_chat_template(mensajes, tokenize=True, add_generation_prompt=True,
                                                 return_dict=True, return_tensors="pt").to(modelo.device)
        with torch.no_grad():
            salida = modelo.generate(**entrada, max_new_tokens=MAXIMO_TOKENS_CARTA, do_sample=False)
        texto = procesador.batch_decode(salida[:, entrada["input_ids"].shape[1]:], skip_special_tokens=True)[0]
        return texto, {"carga_s": round(cargado - inicio, 1), "lectura_s": round(time.perf_counter() - cargado, 1)}
    finally:
        del modelo, procesador
        gc.collect()
        torch.cuda.empty_cache()
