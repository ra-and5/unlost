"""Junta los archivos de unlost/ en el notebook que se entrega y en los
cuadernos por partes, uno por parte de Unlost, que sirven para probar cada una.
No toca evidencias/, donde están los cuadernos por partes ejecutados en Colab, que
enlaza cada parte del de entrega.

Uso: python scripts/exportar_notebook.py [ruta_de_salida]

Un .ipynb es un JSON, así que se escribe con la biblioteca estándar. El
notebook que sale no se edita a mano. Se cambia el código y se vuelve a
generar.
"""

import json
import sys
from pathlib import Path

from partes import base, carta, comun, control, donde, general

RAIZ = comun.RAIZ
SALIDA = RAIZ / "entrega" / "unlost.ipynb"
CUADERNOS = RAIZ / "cuadernos"

# Las piezas en el orden en que se cuentan. El número da el nombre de su cuaderno.
PIEZAS = [base, carta, donde, control]


def notebook(celdas: list[dict], gpu: bool = True) -> dict:
    metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }
    if gpu:
        metadata["accelerator"] = "GPU"
    return {"cells": celdas, "metadata": metadata, "nbformat": 4, "nbformat_minor": 4}


def escribir(ruta: Path, cuaderno: dict) -> Path:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(cuaderno, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return ruta


def preparacion(paquetes: list[str], archivos: list[str], token: bool = False, entrega: bool = False) -> list[dict]:
    texto = ("## 4. Preparación del entorno\n\n"
             "Hay que ejecutarlo con GPU (T4). Estas celdas instalan lo necesario, piden los ejemplos que falten y "
             "definen las funciones que enseñan cada ejemplo y sus métricas.") if entrega else (
        "## Preparación\n\n"
        "Instala lo que falta, pide los archivos de `ejemplos/` que no estén y define las funciones que enseñan "
        "cada ejemplo y sus medidas. Cada respuesta hablada y cada foto marcada quedan en `salidas/`.")
    celdas = [
        comun.celda_markdown(
            texto
            + ("\n\nPara dibujar el plato hay que aceptar la licencia de SD 3.5 Medium en Hugging Face y guardar "
               "el token como secreto `HF_TOKEN` en Colab, con acceso a este cuaderno. Sin él funciona todo "
               "menos el dibujo del plato." if token else ""),
            id="preparacion",
        ),
    ]
    if token:
        celdas.append(comun.celda_codigo(comun.COMPROBAR_TOKEN, titulo="Comprueba el secreto HF_TOKEN"))
    return celdas + [
        comun.celda_codigo(comun.instalacion(paquetes), titulo="Instala lo que falta"),
        comun.celda_codigo(comun.subir_ejemplos(archivos), titulo="Pide los ejemplos que falten"),
        comun.celda_codigo(comun.VER_EJEMPLO, titulo="Las funciones que enseñan cada ejemplo y sus medidas"),
    ]


def nombre_del_cuaderno(numero: int, pieza) -> str:
    return f"{numero}-{pieza.ANCLA}.ipynb"


def construir_cuaderno(pieza, numero: int, raiz: Path = RAIZ) -> dict:
    """El cuaderno de una parte. Lleva todo el código, pero instala y pide solo lo suyo."""
    sin_gpu = "No necesita GPU, también va con CPU, aunque más despacio." if not pieza.GPU else "Hay que ejecutarlo con GPU."
    celdas = [comun.celda_markdown(
        f"# Unlost · {numero}. {pieza.TITULO}\n\n"
        "Cuaderno de trabajo para probar esta parte por separado. No se entrega, el que se entrega es "
        "`entrega/unlost.ipynb`. Se genera con `scripts/exportar_notebook.py` y no se edita a mano. " + sin_gpu
    )]
    celdas += preparacion(pieza.PAQUETES, pieza.archivos(raiz), getattr(pieza, "HF_TOKEN", False))
    celdas += comun.celdas_del_codigo(raiz)
    celdas += pieza.principal(raiz) + pieza.a_fondo(raiz)
    return notebook(celdas, gpu=pieza.GPU)


def construir_notebook(raiz: Path = RAIZ) -> dict:
    """El cuaderno que se entrega, con el formato del de la asignatura: la portada, cómo llegamos,
    la arquitectura y cómo está hecho, la preparación, el código plegado y cada pieza con su modelo, sus ejemplos, cómo llegamos y sus
    métricas."""
    paquetes = [p for pieza in PIEZAS for p in pieza.PAQUETES]
    archivos = [a for pieza in PIEZAS for a in pieza.archivos(raiz)]
    celdas = [comun.celda_markdown(texto, id=id)
              for texto, id in zip(general.portada(raiz), ["portada", "mapa", "historia", "arquitectura", "hecho"])]
    celdas += preparacion(paquetes, archivos, any(getattr(pieza, "HF_TOKEN", False) for pieza in PIEZAS), entrega=True)
    celdas += comun.celdas_del_codigo(raiz, entrega=True)
    for pieza in PIEZAS:
        celdas += pieza.entrega(raiz)
    celdas.append(comun.celda_markdown(general.CONCLUSIONES, id="conclusiones"))
    return notebook(celdas)


def exportar(salida: Path = SALIDA, raiz: Path = RAIZ, construir=construir_notebook) -> Path:
    return escribir(salida, construir(raiz))


def exportar_cuadernos(carpeta: Path = CUADERNOS, raiz: Path = RAIZ) -> list[Path]:
    return [escribir(carpeta / nombre_del_cuaderno(numero, pieza), construir_cuaderno(pieza, numero, raiz))
            for numero, pieza in enumerate(PIEZAS, start=1)]


if __name__ == "__main__":
    ruta = exportar(Path(sys.argv[1]) if len(sys.argv) > 1 else SALIDA)
    print(f"Notebook escrito en {ruta}")
    for cuaderno in exportar_cuadernos():
        print(f"Cuaderno por partes escrito en {cuaderno}")
