"""Lo que comparten todos los cuadernos: crear celdas, instalar, subir los
ejemplos que falten, ver un ejemplo y el código de unlost/."""

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent

# Orden en que se usan las piezas. Cada una solo usa las de antes.
ORDEN = ["perfil", "registro", "voz", "clasificador", "cambio", "carta", "lectura_carta", "plato", "imagen", "donde", "owl", "vectores", "control", "asistente"]

# Lo que instalan todos. Las comillas evitan que la terminal lea «>=» como una redirección.
PAQUETES = ["openai-whisper", "gTTS", '"transformers>=4.57"', "torchvision"]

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


def ancla(nombre: str) -> str:
    """Una etiqueta a la que se puede saltar con [texto](#nombre), en Colab y en Jupyter."""
    return f'<a id="{nombre}"></a>\n\n'


def instalacion(paquetes: list[str]) -> str:
    return "!pip install -q " + " ".join(PAQUETES + [p for p in paquetes if p not in PAQUETES])


def subir_ejemplos(archivos: list[str]) -> str:
    """La celda que pide, carpeta por carpeta, los archivos de ejemplos/ que falten de este cuaderno.
    Cada archivo es «carpeta/nombre», y cada carpeta se sube entera, con Ctrl+A."""
    return f'''import os

NECESARIOS = {sorted(set(archivos))!r}


def faltan_en(lista):
    return [r for r in lista if not os.path.exists(os.path.join("ejemplos", r))]


carpetas = sorted({{r.split("/")[0] for r in faltan_en(NECESARIOS)}})
for carpeta in carpetas:
    from google.colab import files

    faltan = [r.split("/", 1)[1] for r in faltan_en(NECESARIOS) if r.startswith(carpeta + "/")]
    print(f"Faltan {{len(faltan)}} archivos de ejemplos/{{carpeta}}/: {{', '.join(faltan)}}")
    print(f"Sube todo lo de la carpeta ejemplos/{{carpeta}}/ del repositorio: entra en ella, Ctrl+A y Abrir.")
    subidos = files.upload()
    os.makedirs(os.path.join("ejemplos", carpeta), exist_ok=True)
    for nombre, datos in subidos.items():
        with open(os.path.join("ejemplos", carpeta, nombre), "wb") as archivo:
            archivo.write(datos)
        # files.upload también deja una copia en la carpeta actual, que sobra
        if os.path.exists(nombre):
            os.remove(nombre)

if carpetas:
    siguen = faltan_en(NECESARIOS)
    print(f"Siguen faltando: {{', '.join(siguen)}}" if siguen else "Ya están todos en ejemplos/")
'''


# Función de los ejemplos. Reproduce la pregunta, llama a atender (con la foto
# o el vídeo si el ejemplo lo tiene), enseña lo que decidió, reproduce la
# respuesta, que queda en salidas/, enseña la foto marcada si la hay y debajo su
# línea de registro.jsonl. Con los colores esperados de una carta, los compara
# plato a plato, en orden, porque el modelo puede escribir el nombre un poco
# distinto. Con el sitio real de una foto de dónde estoy, enseña la foto y a
# cuántos km cae el punto más probable.
VER_EJEMPLO = '''import json
from IPython.display import Audio, Image, Video, display


def ver_ejemplo(audio, perfil, esperado, imagen=None, colores=None, real=None):
    print("Pregunta")
    display(Audio(audio))
    if real and es_video(imagen):
        display(Video(imagen, embed=True, width=400))
    elif real:
        display(Image(filename=imagen, width=400))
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
    if real and ultima.get("donde"):
        punto = ultima["donde"]["puntos"][0]
        print(f"El punto más probable cae a {distancia_km((punto['lat'], punto['lon']), real):.1f} km del sitio real")
    print("Registro")
    print(json.dumps(ultima, ensure_ascii=False, indent=2))
'''


def llamada_ver_ejemplo(audio: str, perfil: str, esperado: str, imagen: str | None = None,
                        colores: list | None = None, real: list | None = None) -> str:
    """Código de la celda de un ejemplo. La imagen, los colores y el sitio real solo se pasan si el ejemplo los tiene."""
    con_imagen = f", imagen={imagen!r}" if imagen else ""
    con_colores = f", colores={[tuple(c) for c in colores]!r}" if colores else ""
    con_real = f", real={tuple(real)!r}" if real else ""
    return f"ver_ejemplo({audio!r}, {perfil!r}, esperado={esperado!r}{con_imagen}{con_colores}{con_real})"


def nombre_en_ejemplos(ruta: str) -> str:
    """«ejemplos/3-donde/foto.jpg» pasa a «3-donde/foto.jpg», la ruta dentro de ejemplos/."""
    return ruta.removeprefix("ejemplos/")


def sin_imports_internos(codigo: str) -> str:
    # En el notebook todo vive en el mismo espacio de nombres, así que los
    # imports entre archivos de unlost sobran. Por eso se escriben en una línea.
    lineas = codigo.splitlines(keepends=True)
    return "".join(l for l in lineas if not l.startswith("from unlost."))


def celdas_del_codigo(raiz: Path = RAIZ) -> list[dict]:
    """Un título y una celda por archivo de unlost/, en orden. Todos los cuadernos
    llevan todo el código, porque asistente.py necesita los nombres de todas las
    piezas al definirse y los modelos solo se cargan al usarlos."""
    celdas = [celda_markdown(
        ancla("codigo") + "## El código\n\n"
        "Cada archivo de `unlost/`, en el orden en que se usan. Definirlo todo tarda segundos, porque "
        "los modelos se cargan la primera vez que hacen falta."
    )]
    for numero, nombre in enumerate(ORDEN, start=1):
        codigo = (raiz / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        descripcion = ast.get_docstring(ast.parse(codigo)) or ""
        celdas.append(celda_markdown(f"### {numero}. `{nombre}.py`\n\n{descripcion}"))
        celdas.append(celda_codigo(sin_imports_internos(codigo)))
    return celdas
