"""Junta los archivos de unlost/ en el notebook que se entrega.

Uso: python scripts/exportar_notebook.py [ruta_de_salida]

Un .ipynb es un JSON, así que se escribe con la biblioteca estándar. El
notebook que sale no se edita a mano: se cambia el código y se vuelve a
generar.
"""

import ast
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "entrega" / "unlost.ipynb"

# Orden en que se usan las piezas. Cada una solo usa las de antes.
ORDEN = ["perfil", "registro", "voz", "clasificador", "cambio", "carta", "frases_carta", "lectura_carta", "imagen", "asistente"]

INSTALACION = "!pip install -q openai-whisper gTTS easyocr"

EJEMPLOS = Path("ejemplos") / "ejemplos.json"
LIBRES = Path("ejemplos") / "libres.json"  # sin frase, el audio va sin la carpeta delante
CARTA = Path("ejemplos") / "carta.json"

# Si en Colab no está la carpeta ejemplos/, se piden los audios y las fotos y se guardan ahí.
SUBIR_EJEMPLOS = '''import os

if not os.path.isdir("ejemplos"):
    from google.colab import files

    print("No encuentro la carpeta ejemplos/. Sube los audios y las fotos de la demo, todos los .wav, .jpg y .png de ejemplos/ del repositorio.")
    subidos = files.upload()
    os.makedirs("ejemplos", exist_ok=True)
    for nombre, datos in subidos.items():
        with open(os.path.join("ejemplos", nombre), "wb") as archivo:
            archivo.write(datos)
        # files.upload también deja una copia en la carpeta actual, que sobra
        if os.path.exists(nombre):
            os.remove(nombre)
    print(f"Guardados {len(subidos)} archivos en ejemplos/")
'''

# Función de la demo. Reproduce la pregunta, llama a atender (con la foto o el
# vídeo si el ejemplo lo tiene), enseña lo que decidió, reproduce la respuesta,
# que queda en salidas/, enseña la foto marcada si la hay y debajo su línea de
# registro.jsonl. Con los colores esperados de una carta, los compara plato a
# plato, en orden, porque el OCR puede leer mal alguna letra del nombre.
VER_EJEMPLO = '''import json
from IPython.display import Audio, Image, display


def ver_ejemplo(audio, perfil, esperado, imagen=None, colores=None):
    print("Pregunta")
    display(Audio(audio))
    respuesta = atender(audio, PERFILES_DEMO[perfil], imagen=imagen)
    print(f"Oído: {respuesta.oido}")
    print(f"Elección: {respuesta.eleccion} (se esperaba {esperado})")
    print(f"Respuesta: {respuesta.texto}")
    if respuesta.audio:
        display(Audio(respuesta.audio))
    if respuesta.imagen_respuesta:
        display(Image(filename=respuesta.imagen_respuesta))
    with open(RUTA_REGISTRO, encoding="utf-8") as archivo:
        ultima = json.loads(archivo.readlines()[-1])
    if colores:
        platos = (ultima.get("carta") or {}).get("platos") or []
        print(f"Colores ({len(platos)} platos leídos, {len(colores)} esperados)")
        for i, (nombre, color) in enumerate(colores):
            sale = platos[i] if i < len(platos) else None
            marca = "✓" if sale and sale["color"] == color else "✗"
            leido = f"{sale['nombre']}, {sale['color']}" if sale else "no leído"
            print(f"  {marca} {i + 1}. {nombre}: se esperaba {color}, sale {leido}")
    print("Registro")
    print(json.dumps(ultima, ensure_ascii=False, indent=2))
'''

NOMBRES = {"lucia": "Lucía", "tom": "Tom"}


def celda_markdown(texto: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": texto.splitlines(keepends=True)}


def celda_codigo(codigo: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": codigo.splitlines(keepends=True),
    }


def llamada_ver_ejemplo(audio: str, perfil: str, esperado: str, imagen: str | None = None,
                        colores: list | None = None) -> str:
    """Código de la celda de un ejemplo. La imagen y los colores solo se pasan si el ejemplo los tiene."""
    con_imagen = f", imagen={imagen!r}" if imagen else ""
    con_colores = f", colores={[tuple(c) for c in colores]!r}" if colores else ""
    return f"ver_ejemplo({audio!r}, {perfil!r}, esperado={esperado!r}{con_imagen}{con_colores})"


EMOJI = {"verde": "🟢", "amarillo": "🟡", "rojo": "🔴", "gris": "⚪"}


def tabla_de_colores(ejemplos: list[dict]) -> str:
    """La tabla de lo que tiene que salir con la carta preparada, un plato por fila."""
    quienes = [NOMBRES[e["perfil"]] for e in ejemplos]
    filas = ["| Plato | " + " | ".join(quienes) + " |", "|---|" + "---|" * len(quienes)]
    for i, (nombre, _) in enumerate(ejemplos[0]["esperado"]):
        colores = [EMOJI[e["esperado"][i][1]] + " " + e["esperado"][i][1] for e in ejemplos]
        filas.append(f"| {i + 1}. {nombre} | " + " | ".join(colores) + " |")
    return "\n".join(filas)


def celdas_de_la_carta(raiz: Path) -> list[dict]:
    """La carta sin sustos en dos partes, cómo funciona con una carta preparada
    y pruebas con cartas reales de Roma, y al final el cartel del criterio 9."""
    carta = json.loads((raiz / CARTA).read_text(encoding="utf-8"))
    como = carta["como_funciona"]
    celdas = [
        celda_markdown(
            "## La carta sin sustos\n\n"
            "Cada ejemplo enseña lo que dice Unlost, la foto marcada (también en `salidas/`, con el nombre "
            "del audio y el de la foto) y su línea de registro, con el color y el motivo de cada plato."
        ),
        celda_markdown(
            "### Cómo funciona\n\n"
            "`carta_preparada.png` es una carta de prueba hecha por nosotros, no la de un restaurante. "
            "La hicimos para que salgan los cuatro colores y se vea cada regla. Lucía es celíaca, vegetariana "
            "y tiene 15 € por plato. Tom tiene alergia a los frutos secos y 12 £ por plato (unos 14,40 €). "
            "Con la misma carta, a cada uno le tiene que salir esto.\n\n" + tabla_de_colores(como)
        ),
    ]
    for ejemplo in como:
        celdas.append(celda_markdown(f"#### {NOMBRES[ejemplo['perfil']]} dice «{ejemplo['frase']}»"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(
            ejemplo["audio"], ejemplo["perfil"], "carta", ejemplo["imagen"], ejemplo["esperado"])))

    celdas.append(celda_markdown(
        "### Pruebas con cartas reales de Roma\n\n"
        "Fotos de cartas de verdad, hechas en Roma, con la pregunta de Lucía. Aquí no hay colores "
        "esperados. Se ve qué hace Unlost con cartas que no hemos preparado nosotros, con sus "
        "columnas, sus fotos torcidas y sus leyendas de alérgenos.\n\n"
        "**Límite conocido.** En la carta de Mama Eat los platos vegetarianos llevan un icono de hoja, "
        "y el OCR no lee iconos. Para Lucía la carta no dice que sean vegetarianos y salen grises."
    ))
    for real in carta["cartas_reales"]:
        celdas.append(celda_markdown(f"#### {real['restaurante']}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(real["audio"], real["perfil"], "carta", real["imagen"])))

    cartel = carta["cartel"]
    celdas.append(celda_markdown(
        f"### Criterio {cartel['criterio']} · Un cartel del metro\n\n"
        f"{NOMBRES[cartel['perfil']]} dice «{cartel['frase']}» mirando un cartel del metro de Roma. "
        "No es una carta, así que Unlost lo tiene que decir y pedir otra foto, sin inventarse platos."
    ))
    celdas.append(celda_codigo(llamada_ver_ejemplo(cartel["audio"], cartel["perfil"], "carta", cartel["imagen"])))
    return celdas


def sin_imports_internos(codigo: str) -> str:
    # En el notebook todo vive en el mismo espacio de nombres, así que los
    # imports entre archivos de unlost sobran. Por eso se escriben en una línea.
    lineas = codigo.splitlines(keepends=True)
    return "".join(l for l in lineas if not l.startswith("from unlost."))


def construir_notebook(raiz: Path = RAIZ) -> dict:
    celdas = [
        celda_markdown(
            "# Unlost\n\n"
            "*Never lost in translation.* Asistente de viaje para gafas de realidad aumentada.\n\n"
            "Este notebook se genera con `scripts/exportar_notebook.py` a partir del repositorio. "
            "Hay que ejecutarlo con GPU."
        ),
        celda_codigo(INSTALACION),
    ]
    for numero, nombre in enumerate(ORDEN, start=1):
        codigo = (raiz / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        descripcion = ast.get_docstring(ast.parse(codigo)) or ""
        celdas.append(celda_markdown(f"## {numero}. `{nombre}.py`\n\n{descripcion}"))
        celdas.append(celda_codigo(sin_imports_internos(codigo)))

    celdas.append(
        celda_markdown(
            "## Demo\n\n"
            "Un ejemplo por criterio de aceptación de elegir funcionalidad. Los audios están en "
            "`ejemplos/`. Si no están en Colab, la celda siguiente pide subirlos. "
            "Cada respuesta hablada queda en `salidas/` con el nombre de su audio."
        )
    )
    celdas.append(celda_codigo(SUBIR_EJEMPLOS))
    celdas.append(celda_codigo(VER_EJEMPLO))
    ejemplos = json.loads((raiz / EJEMPLOS).read_text(encoding="utf-8"))
    for ejemplo in ejemplos:
        quien = NOMBRES[ejemplo["perfil"]]
        celdas.append(celda_markdown(f"### Criterio {ejemplo['criterio']} · {quien} dice «{ejemplo['frase']}»"))
        celdas.append(
            celda_codigo(
                llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], ejemplo["esperado"], ejemplo.get("imagen"))
            )
        )

    celdas += celdas_de_la_carta(raiz)

    celdas.append(
        celda_markdown(
            "## Prueba a ciegas\n\n"
            "Audios grabados sin frase escrita en ningún sitio. Lo que dice cada uno solo lo sabe "
            "Whisper, así que aquí se ve si Unlost acierta con frases que no se usaron al programarlo."
        )
    )
    libres = json.loads((raiz / LIBRES).read_text(encoding="utf-8"))
    for numero, libre in enumerate(libres, start=1):
        audio = (LIBRES.parent / libre["audio"]).as_posix()
        celdas.append(celda_markdown(f"### Libre {numero} · {NOMBRES[libre['perfil']]}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(audio, libre["perfil"], libre["esperado"])))

    return {
        "cells": celdas,
        "metadata": {
            "accelerator": "GPU",
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 4,
    }


def exportar(salida: Path = SALIDA, raiz: Path = RAIZ) -> Path:
    salida.parent.mkdir(parents=True, exist_ok=True)
    notebook = construir_notebook(raiz)
    salida.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return salida


if __name__ == "__main__":
    ruta = exportar(Path(sys.argv[1]) if len(sys.argv) > 1 else SALIDA)
    print(f"Notebook escrito en {ruta}")
