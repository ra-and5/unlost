"""Genera cuadernos/comparar_lectura.ipynb, que compara en Colab cinco formas
de leer la carta: EasyOCR con Qwen2.5 (1.5B, 3B y 7B en 4 bits) o Qwen3-VL
(2B y 4B). No se entrega: su tabla y una foto van al cuaderno de entrega.

Uso: python scripts/hacer_comparar_lectura.py

El cuaderno lleva tal cual el código de unlost/ que usa y el de
scripts/comparar_lectura.py, para que lo que se mide sea lo que se entrega.
"""

import json
import re
from pathlib import Path

from hacer_carta_preparada import SECCIONES
from partes.comun import celda_codigo, celda_markdown, sin_imports_internos

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "cuadernos" / "comparar_lectura.ipynb"
CODIGO_UNLOST = ["perfil", "cambio", "carta", "lectura_carta", "imagen"]
PREPARADA = "2-carta/carta_preparada.png"
RIONE = "2-carta/carta_rione_13.jpg"


def esperados() -> dict[str, list[tuple[str, str]]]:
    """Los colores esperados de la carta preparada para cada perfil, los de ejemplos/carta.json."""
    carta = json.loads((RAIZ / "ejemplos" / "carta.json").read_text(encoding="utf-8"))
    return {e["perfil"]: [tuple(p) for p in e["esperado"]] for e in carta["como_funciona"]}


def precios() -> dict[str, float]:
    """Los precios reales de la carta preparada, los que dibuja hacer_carta_preparada.py."""
    return {re.sub(r"^\d+\.\s*", "", nombre): float(precio.split()[0].replace(",", "."))
            for _, platos in SECCIONES for nombre, precio, _ in platos}


INTRO = """
# Unlost · comparar cómo se lee la carta

No se entrega. Repite el 15/12, con el código de ahora, la comparación del 07/12 (que no se guardó) para contestar a «¿por qué un modelo de visión y no EasyOCR con un LLM?». Se genera con `scripts/hacer_comparar_lectura.py` y hay que ejecutarlo con GPU (T4).

| Lector | Qué ve | Memoria |
|---|---|---|
| EasyOCR + Qwen2.5-1.5B | El texto del OCR, una línea por renglón con su caja | float16 |
| EasyOCR + Qwen2.5-3B | Lo mismo | float16 |
| EasyOCR + Qwen2.5-7B | Lo mismo | 4 bits, en float16 no cabe en la T4 |
| Qwen3-VL-2B | La foto entera | float16 |
| Qwen3-VL-4B | La foto entera. Es el que usa Unlost | float16 |

Las mismas condiciones para los cinco: la misma pregunta (`INSTRUCCIONES` de `lectura_carta.py`, «de este texto» para los de OCR), sin muestreo y con 10 minutos como mucho por carta. Cada lector se carga, lee las dos cartas y se libera antes del siguiente, y EasyOCR lee cada carta una sola vez y su tiempo se suma a los tres de OCR. La respuesta de todos pasa por las mismas reglas que en Unlost, `platos_de_la_respuesta` y `pintar`, con el cambio fijo de `cambio.py`.

**Qué se mide.** Con la carta preparada, que sabemos cómo es, para Lucía y para Tom: platos leídos de 7, colores bien de 7, **verdes falsos** (verde donde la carta dice rojo o gris, el error que puede hacer daño) y precios bien de 7. Con Rione 13, una carta real sin verdad de referencia: platos leídos, cuántos con precio y la foto marcada para verla a ojo. Por lector, segundos de carga, de lectura por carta y memoria máxima de GPU.
"""

INSTALAR = """
!pip install -q easyocr bitsandbytes accelerate "transformers>=4.57"
"""


def pedir_fotos() -> str:
    return f'''
import os

from google.colab import files

for ruta in {[PREPARADA, RIONE]!r}:
    if not os.path.exists(os.path.join("ejemplos", ruta)):
        print(f"Falta ejemplos/{{ruta}}. Súbela desde el repositorio.")
        for nombre, datos in files.upload().items():
            os.makedirs(os.path.dirname(os.path.join("ejemplos", ruta)), exist_ok=True)
            with open(os.path.join("ejemplos", ruta), "wb") as archivo:
                archivo.write(datos)
            if os.path.exists(nombre):
                os.remove(nombre)  # files.upload deja otra copia aquí
print("Las dos cartas están en ejemplos/")
'''


def datos() -> str:
    return f'''
# Lo que sabemos de la carta preparada: el color de cada plato para cada
# perfil (ejemplos/carta.json) y su precio (scripts/hacer_carta_preparada.py).
ESPERADO = {json.dumps(esperados(), ensure_ascii=False, indent=1)}
PRECIOS = {json.dumps(precios(), ensure_ascii=False, indent=1)}
PREPARADA = "ejemplos/{PREPARADA}"
RIONE = "ejemplos/{RIONE}"
FOTOS = [PREPARADA, RIONE]
'''


EJECUTAR = '''
import json
import os

os.makedirs("salidas/lectura", exist_ok=True)
OCR = leer_con_easyocr(FOTOS)
print({k: v for k, v in OCR.items() if k != "fotos"}, {f: (v["lineas"], v["lectura_s"]) for f, v in OCR["fotos"].items()})

RESULTADOS = []
for lector in LECTORES:
    RESULTADOS.append(leer_con(lector, FOTOS, OCR))
    r = RESULTADOS[-1]
    print(r["lector"], "· carga", r.get("carga_s"), "s · lectura", {f: v["lectura_s"] for f, v in r["fotos"].items()}, "·", r["memoria_gb"], "GB", "·", r["error"] or "")
    # Se guarda tras cada lector, por si Colab se corta a mitad.
    with open("salidas/lectura/respuestas.json", "w", encoding="utf-8") as archivo:
        json.dump({"ocr": OCR, "lectores": RESULTADOS}, archivo, ensure_ascii=False, indent=1)
'''

MEDIR = '''
from PIL import Image

FILAS = []
for r in RESULTADOS:
    fila = {"lector": r["lector"], "carga_s": r.get("carga_s"), "memoria_gb": r["memoria_gb"], "error": r["error"], "cortada": []}
    for foto, leido in r["fotos"].items():
        with Image.open(foto) as imagen:
            ancho, alto = imagen.size
        corto = "preparada" if foto == PREPARADA else "rione"
        fila[f"lectura_{corto}_s"] = leido["lectura_s"]
        for perfil in ("lucia", "tom"):
            lectura = leer_y_pintar(leido["respuesta"], PERFILES_DEMO[perfil], ancho, alto)
            if (lectura.cortada or leido["al_limite"]) and corto not in fila["cortada"]:
                fila["cortada"].append(corto)
            esperado = [tuple(p) for p in ESPERADO[perfil]]
            fila[f"{corto}_{perfil}"] = medir(lectura, esperado, PRECIOS) if corto == "preparada" else contar(lectura)
            platos = [] if lectura.no_vale else lectura.platos
            ruta = f"salidas/lectura/{nombre_de_archivo(r['lector'])}_{corto}_{perfil}.jpg"
            fila[f"foto_{corto}_{perfil}"] = marcar(foto, marcas_de(platos, lectura.moneda), ruta)
    FILAS.append(fila)

print(CABECERA)
for fila in FILAS:
    print(linea_de_tabla(fila))

with open("salidas/lectura/medidas.json", "w", encoding="utf-8") as archivo:
    json.dump(FILAS, archivo, ensure_ascii=False, indent=1)
'''

FOTOS = '''
from PIL import ImageDraw

# Una fila por lector: la carta preparada con Lucía y con Tom, y Rione 13 con Lucía y con Tom.
COLUMNAS = [("preparada", "lucia"), ("preparada", "tom"), ("rione", "lucia"), ("rione", "tom")]
ALTO_MINI = 520
minis = [[Image.open(f[f"foto_{c}_{p}"]) if f.get(f"foto_{c}_{p}") else None for c, p in COLUMNAS] for f in FILAS]
ancho_mini = max(m.width * ALTO_MINI // m.height for fila in minis for m in fila if m)
LETRA = _letra(26)  # la de imagen.py, con tildes
cuadricula = Image.new("RGB", (380 + ancho_mini * len(COLUMNAS), 40 + ALTO_MINI * len(FILAS)), "white")
dibujo = ImageDraw.Draw(cuadricula)
for c, (carta, perfil) in enumerate(COLUMNAS):
    dibujo.text((380 + c * ancho_mini + 8, 6), f"{carta} · {perfil}", fill="black", font=LETRA)
for f, (fila, mini) in enumerate(zip(FILAS, minis)):
    dibujo.text((8, 40 + f * ALTO_MINI + ALTO_MINI // 2), fila["lector"].replace(" + ", " +\\n"), fill="black", font=LETRA)
    for c, m in enumerate(mini):
        if m:
            cuadricula.paste(m.resize((m.width * ALTO_MINI // m.height, ALTO_MINI)), (380 + c * ancho_mini, 40 + f * ALTO_MINI))
cuadricula.save("salidas/lectura/cuadricula.jpg", quality=85)
display(cuadricula)
'''

LEER = """
## Cómo leerlo

- **Verdes falsos** es la columna que más pesa: un verde que no toca le dice al viajero que puede comer algo que la carta marca con su alergia o que no aclara. Uno solo ya descarta al lector.
- Un lector con OCR solo ve líneas sueltas. Si junta la descripción de un plato con el precio del siguiente o se salta la línea de los números de alérgenos, el código no lo puede arreglar después.
- **Cortada** quiere decir que llegó a los 10 minutos o al máximo de tokens: cuenta lo que llegó entero, igual que en Unlost.
- Rione 13 no tiene verdad de referencia, así que se mira en la cuadrícula: si cada plato está en su caja, con su precio, y si se mezclan las columnas.

Descarga `salidas/lectura/medidas.json`, `salidas/lectura/respuestas.json` y `salidas/lectura/cuadricula.jpg` para guardarlos.
"""


def codigo() -> list[dict]:
    celdas = [celda_codigo(sin_imports_internos((RAIZ / "unlost" / f"{n}.py").read_text(encoding="utf-8")), titulo=f"unlost/{n}.py")
              for n in CODIGO_UNLOST]
    propio = sin_imports_internos((RAIZ / "scripts" / "comparar_lectura.py").read_text(encoding="utf-8"))
    return celdas + [celda_codigo(propio, titulo="scripts/comparar_lectura.py")]


def construir() -> dict:
    celdas = [celda_markdown(INTRO.strip("\n")), celda_codigo(INSTALAR.strip("\n")), celda_codigo(pedir_fotos().strip("\n")),
              celda_markdown("## El código\n\nEl de `unlost/` que se usa, tal cual, y el de la comparación, plegados.")]
    celdas += codigo()
    celdas += [celda_codigo(datos().strip("\n")), celda_markdown("## Leer las dos cartas con cada lector"),
               celda_codigo(EJECUTAR.strip("\n")), celda_markdown("## Medidas"), celda_codigo(MEDIR.strip("\n")),
               celda_markdown("## Las fotos marcadas"), celda_codigo(FOTOS.strip("\n")), celda_markdown(LEER.strip("\n"))]
    metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                "language_info": {"name": "python"}, "accelerator": "GPU"}
    return {"cells": celdas, "metadata": metadata, "nbformat": 4, "nbformat_minor": 4}


if __name__ == "__main__":
    SALIDA.write_text(json.dumps(construir(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Cuaderno escrito en {SALIDA}")
