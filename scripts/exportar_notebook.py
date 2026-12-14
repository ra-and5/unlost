"""Junta los archivos de unlost/ en el notebook que se entrega y en los
cuadernos por partes, uno por parte de Unlost, que sirven para probar cada una.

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


def preparacion(paquetes: list[str], archivos: list[str], token: bool = False) -> list[dict]:
    celdas = [
        comun.celda_markdown(
            comun.ancla("preparacion") + "## Preparación\n\n"
            "Instala lo que falta, pide los archivos de `ejemplos/` que no estén y define la función que "
            "enseña cada ejemplo. Cada respuesta hablada y cada foto marcada quedan en `salidas/`."
        ),
    ]
    if token:
        celdas.append(comun.celda_codigo(comun.COMPROBAR_TOKEN))
    return celdas + [
        comun.celda_codigo(comun.instalacion(paquetes)),
        comun.celda_codigo(comun.subir_ejemplos(archivos)),
        comun.celda_codigo(comun.VER_EJEMPLO),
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
    """El cuaderno que se entrega. La portada con el índice, la preparación, el
    código, la parte principal de cada pieza, el resumen y los anexos."""
    paquetes = [p for pieza in PIEZAS for p in pieza.PAQUETES]
    archivos = [a for pieza in PIEZAS for a in pieza.archivos(raiz)]
    celdas = [comun.celda_markdown(general.PORTADA + general.indice(PIEZAS))]
    celdas += preparacion(paquetes, archivos, any(getattr(pieza, "HF_TOKEN", False) for pieza in PIEZAS))
    celdas += comun.celdas_del_codigo(raiz)
    for pieza in PIEZAS:
        celdas += pieza.principal(raiz)
    celdas.append(comun.celda_markdown(general.RESUMEN))
    celdas.append(comun.celda_markdown(
        "# Anexos\n\nPara profundizar en cada parte. Cada anexo vuelve a su parte con ↩."))
    for pieza in PIEZAS:
        celdas += pieza.a_fondo(raiz)
    celdas.append(comun.celda_markdown(general.ANEXO_T4))
    celdas.append(comun.celda_markdown(general.ANEXO_TRABAJO))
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
