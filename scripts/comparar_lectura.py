"""Comparar cinco formas de leer la carta: EasyOCR con un LLM de texto
(Qwen2.5 de 1.5B, 3B y 7B en 4 bits) o un modelo de visión que ve la página
(Qwen3-VL de 2B y 4B). No es parte de Unlost: lo usa
cuadernos/comparar_lectura.ipynb, que genera scripts/hacer_comparar_lectura.py.
Todos los lectores reciben la misma pregunta y su respuesta pasa por las mismas
reglas que en Unlost (platos_de_la_respuesta y pintar)."""

import difflib
import re
import unicodedata
from dataclasses import dataclass

from unlost.cambio import cambio, importe
from unlost.carta import GRIS, ROJO, VERDE, Plato, pintar
from unlost.imagen import Marca
from unlost.lectura_carta import INSTRUCCIONES, MAXIMO_TOKENS_CARTA, Lectura, platos_de_la_respuesta
from unlost.perfil import Perfil


@dataclass(frozen=True)
class Lector:
    nombre: str
    modelo: str               # el de Hugging Face
    con_ocr: bool             # True: EasyOCR y un LLM de texto. False: un modelo de visión
    cuatro_bits: bool = False


LECTORES = [
    Lector("EasyOCR + Qwen2.5-1.5B", "Qwen/Qwen2.5-1.5B-Instruct", True),
    Lector("EasyOCR + Qwen2.5-3B", "Qwen/Qwen2.5-3B-Instruct", True),
    Lector("EasyOCR + Qwen2.5-7B (4 bits)", "Qwen/Qwen2.5-7B-Instruct", True, cuatro_bits=True),
    Lector("Qwen3-VL-2B", "Qwen/Qwen3-VL-2B-Instruct", False),
    Lector("Qwen3-VL-4B", "Qwen/Qwen3-VL-4B-Instruct", False),
]
IDIOMAS_OCR = ["it", "es", "en", "fr", "de", "pt"]  # alfabeto latino, se pueden juntar
SEGUNDOS_MAXIMOS = 600  # por carta, para que ningún lector cuelgue el cuaderno

# La misma pregunta que a Qwen3-VL, pero sobre el texto del OCR.
INSTRUCCIONES_TEXTO = INSTRUCCIONES.replace("de esta foto", "de este texto")


def texto_del_ocr(resultado, ancho: int, alto: int) -> str:
    """Lo que leyó EasyOCR, una línea por renglón con su caja de 0 a 1000
    delante, como las cajas que se le piden al modelo («[80, 160, 500, 180] Carciofi»)."""
    lineas = []
    for esquinas, texto, _confianza in resultado:
        xs, ys = [p[0] for p in esquinas], [p[1] for p in esquinas]
        caja = [round(min(xs) * 1000 / ancho), round(min(ys) * 1000 / alto),
                round(max(xs) * 1000 / ancho), round(max(ys) * 1000 / alto)]
        lineas.append(f"{caja} {texto}")
    return "\n".join(lineas)


def _sin_red(de, a):
    raise OSError("sin red: la comparación usa el cambio fijo")


def leer_y_pintar(respuesta: str, perfil: Perfil, ancho: int, alto: int) -> Lectura:
    """Lo que haría Unlost con la respuesta: sacar los platos y darles color.
    El cambio es el fijo de cambio.py, para que la medida no dependa de la red."""
    lectura = platos_de_la_respuesta(respuesta, perfil, ancho, alto)
    if not lectura.no_vale:
        pintar(lectura.platos, perfil, cambio(lectura.moneda, perfil.moneda, _sin_red) if lectura.moneda else None)
    return lectura


def clave(nombre: str) -> str:
    """El nombre sin el número del plato, tildes, mayúsculas ni espacios de más."""
    nombre = re.sub(r"^\s*\d{1,3}\s*[.)]?\s*", "", nombre)
    nombre = unicodedata.normalize("NFKD", nombre.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^\w\s]", " ", nombre).split())


def casar(leidos: list[str], esperados: list[str], minimo: float = 0.8) -> dict[str, int]:
    """Qué plato leído es cada esperado, por el parecido de los nombres. Cada
    leído casa con un solo esperado, empezando por las parejas más parecidas."""
    parejas = sorted(((difflib.SequenceMatcher(None, clave(l), clave(e)).ratio(), i, e)
                      for i, l in enumerate(leidos) for e in esperados), reverse=True)
    casados, usados = {}, set()
    for parecido, i, esperado in parejas:
        if parecido >= minimo and esperado not in casados and i not in usados:
            casados[esperado] = i
            usados.add(i)
    return casados


def medir(lectura: Lectura, esperado: list[tuple[str, str]], precios: dict[str, float]) -> dict:
    """Con la carta preparada: cuántos platos de los esperados se leyeron, con
    el color bien y con el precio bien, y los verdes falsos (verde donde la
    carta dice rojo o gris, el error que puede hacer daño). Si Unlost diría que
    la foto no vale, el viajero no ve ningún plato."""
    platos = [] if lectura.no_vale else lectura.platos
    casados = casar([p.nombre for p in platos], [nombre for nombre, _ in esperado])
    medida = {"leidos": len(casados), "colores_bien": 0, "verdes_falsos": 0, "precios_bien": 0,
              "de_mas": len(platos) - len(casados), "total": len(esperado)}
    for nombre, color in esperado:
        if nombre not in casados:
            continue
        plato = platos[casados[nombre]]
        medida["colores_bien"] += plato.color == color
        medida["verdes_falsos"] += plato.color == VERDE and color in (ROJO, GRIS)
        medida["precios_bien"] += plato.precio is not None and abs(plato.precio - precios[nombre]) < 0.01
    return medida


def contar(lectura: Lectura) -> dict:
    """Con una carta sin verdad de referencia (Rione 13): platos leídos y cuántos con precio."""
    platos = [] if lectura.no_vale else lectura.platos
    return {"leidos": len(platos), "con_precio": sum(p.precio is not None for p in platos)}


def marcas_de(platos: list[Plato], moneda: str | None) -> list[Marca]:
    """Un recuadro por plato con caja, con su precio, o «?» si es gris, como en Unlost."""
    marcas = []
    for plato in platos:
        if not plato.caja:
            continue
        rotulo = "?" if plato.color == GRIS else (importe(plato.precio, moneda or "", "es").strip() if plato.precio is not None else "")
        marcas.append(Marca(plato.caja, plato.color, rotulo))
    return marcas


CABECERA = ("| Lector | Platos leídos (Lucía · Tom) | Colores bien | Verdes falsos | Precios bien "
            "| Rione 13: platos (con precio) | Carga (s) | Lectura preparada · Rione 13 (s) | GPU (GB) | Cortada |\n"
            "|---|---|---|---|---|---|---|---|---|---|")


def linea_de_tabla(fila: dict) -> str:
    """Una fila de la tabla en markdown, con «-» en lo que no llegó."""
    lu, to, ri = fila.get("preparada_lucia"), fila.get("preparada_tom"), fila.get("rione_tom")

    def de(m, clave, total=True):
        return "-" if not m else f"{m[clave]}/{m['total']}" if total else str(m[clave])

    def o(valor):
        return "-" if valor is None else str(valor)

    rione = f"{ri['leidos']} ({ri['con_precio']})" if ri else "-"
    nota = ", ".join(fila.get("cortada", [])) or fila.get("error") or ""
    return (f"| {fila['lector']} | {de(lu, 'leidos')} · {de(to, 'leidos')} | {de(lu, 'colores_bien')} · {de(to, 'colores_bien')} "
            f"| {de(lu, 'verdes_falsos', False)} · {de(to, 'verdes_falsos', False)} | {de(lu, 'precios_bien')} · {de(to, 'precios_bien')} "
            f"| {rione} | {o(fila.get('carga_s'))} | {o(fila.get('lectura_preparada_s'))} · {o(fila.get('lectura_rione_s'))} "
            f"| {o(fila.get('memoria_gb'))} | {nota} |")


def nombre_de_archivo(lector: str) -> str:
    """«EasyOCR + Qwen2.5-7B (4 bits)» pasa a «EasyOCR_Qwen2.5-7B_4_bits»."""
    return "_".join(re.sub(r"[^\w.-]+", " ", lector).split())


# Lo que necesita GPU, con los imports dentro para probar lo demás sin ellos.

def _liberar():
    import gc

    import torch

    gc.collect()
    torch.cuda.empty_cache()


def leer_con_easyocr(fotos: list[str]) -> dict:
    """Carga EasyOCR, lee cada carta una vez y lo suelta. Por foto, su texto y
    sus segundos. Se suma a cada lector con OCR."""
    import time

    import easyocr
    import torch
    from PIL import Image

    torch.cuda.reset_peak_memory_stats()
    lector = None
    try:
        inicio = time.perf_counter()
        lector = easyocr.Reader(IDIOMAS_OCR)
        resultado = {"carga_s": round(time.perf_counter() - inicio, 1), "fotos": {}}
        for foto in fotos:
            with Image.open(foto) as imagen:
                ancho, alto = imagen.size
            inicio = time.perf_counter()
            lineas = lector.readtext(foto)
            resultado["fotos"][foto] = {"texto": texto_del_ocr(lineas, ancho, alto), "lineas": len(lineas),
                                        "lectura_s": round(time.perf_counter() - inicio, 1)}
        resultado["memoria_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 1)
        return resultado
    finally:
        del lector
        _liberar()


def _cargar(lector: Lector):
    import torch
    from transformers import (AutoModelForCausalLM, AutoModelForImageTextToText, AutoProcessor, AutoTokenizer,
                              BitsAndBytesConfig)

    if not lector.con_ocr:  # en float16, como en Unlost: la T4 no tiene bfloat16
        return (AutoProcessor.from_pretrained(lector.modelo),
                AutoModelForImageTextToText.from_pretrained(lector.modelo, dtype=torch.float16, device_map="cuda"))
    ajustes = ({"quantization_config": BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)}
               if lector.cuatro_bits else {"dtype": torch.float16})
    return AutoTokenizer.from_pretrained(lector.modelo), AutoModelForCausalLM.from_pretrained(lector.modelo, device_map="cuda", **ajustes)


def _entrada(lector: Lector, procesador, foto: str, texto_ocr: str | None):
    if lector.con_ocr:
        conversacion = [{"role": "system", "content": INSTRUCCIONES_TEXTO}, {"role": "user", "content": texto_ocr}]
        texto = procesador.apply_chat_template(conversacion, tokenize=False, add_generation_prompt=True)
        return procesador(texto, return_tensors="pt")
    from PIL import Image

    mensajes = [{"role": "user", "content": [{"type": "image", "image": Image.open(foto).convert("RGB")},
                                             {"type": "text", "text": INSTRUCCIONES}]}]
    return procesador.apply_chat_template(mensajes, tokenize=True, add_generation_prompt=True,
                                          return_dict=True, return_tensors="pt")


def leer_con(lector: Lector, fotos: list[str], ocr: dict | None = None) -> dict:
    """Carga el lector, lee cada carta y lo suelta, también si falla. Por foto,
    la respuesta y sus segundos. Con OCR se suman los de EasyOCR."""
    import time

    import torch

    torch.cuda.reset_peak_memory_stats()
    resultado = {"lector": lector.nombre, "error": None, "fotos": {}}
    procesador = modelo = None
    try:
        inicio = time.perf_counter()
        procesador, modelo = _cargar(lector)
        resultado["carga_s"] = round(time.perf_counter() - inicio + (ocr["carga_s"] if lector.con_ocr else 0), 1)
        for foto in fotos:
            del_ocr = ocr["fotos"][foto] if lector.con_ocr else None
            entrada = _entrada(lector, procesador, foto, del_ocr and del_ocr["texto"]).to(modelo.device)
            inicio = time.perf_counter()
            with torch.no_grad():
                salida = modelo.generate(**entrada, max_new_tokens=MAXIMO_TOKENS_CARTA, do_sample=False,
                                         max_time=SEGUNDOS_MAXIMOS)
            segundos = time.perf_counter() - inicio
            nuevos = salida[:, entrada["input_ids"].shape[1]:]
            resultado["fotos"][foto] = {
                "respuesta": procesador.batch_decode(nuevos, skip_special_tokens=True)[0],
                "lectura_s": round(segundos + (del_ocr["lectura_s"] if del_ocr else 0), 1),
                "al_limite": segundos >= SEGUNDOS_MAXIMOS,
            }
    except Exception as error:
        resultado["error"] = f"{type(error).__name__}: {error}"[:300]
    finally:
        memoria = torch.cuda.max_memory_allocated() / 1e9
        del modelo, procesador
        _liberar()
    resultado["memoria_gb"] = round(max(memoria, ocr["memoria_gb"] if lector.con_ocr else 0), 1)
    return resultado
