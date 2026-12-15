"""Lo del cuaderno de entrega que no es de ninguna parte: la portada, con el
formato del cuaderno de la asignatura (título, unas líneas, la entrada y la
salida), y tres bloques antes de la preparación: cómo llegamos aquí, la
arquitectura final y cómo está hecho."""

from pathlib import Path

from partes.comun import REPO, enlace_evidencia, imagen

ARQUITECTURA = Path("docs") / "entrega" / "arquitectura.jpg"
FLUJO = Path("docs") / "entrega" / "openspec.jpg"

PORTADA = (
    "# Unlost: asistente de viaje multimodal para gafas de realidad aumentada\n"
    "\n"
    "*Never lost in translation*\n"
    "\n"
    "Unlost es un asistente de viaje pensado para unas gafas de realidad aumentada. El viajero habla, las"
    " gafas captan lo que tiene delante y Unlost le responde por voz teniendo en cuenta su perfil. Tiene "
    "tres funcionalidades: leer una carta, decir dónde está el viajero y revisar la bandeja del control "
    "de seguridad.\n"
    "\n"
    "- **Entrada:** audio + foto o vídeo + el perfil del viajero (idioma, alergias, dieta y presupuesto).\n"
    "- **Salida:** la imagen marcada, la respuesta por voz y una línea en `registro.jsonl` con el porqué."
)

HISTORIA = (
    "## 1. Evolución del proyecto\n"
    "\n"
    "Lo que nos dijo el profesor en cada seguimiento y cómo cambió el proyecto.\n"
    "\n"
    "- **S1 · 26/11.** Propusimos la carta, los paneles de la estación y ¿me están timando? La carta le "
    "convenció. Los paneles se quedaron como un caso más de la carta.\n"
    "- **S2 · 03/12.** Presentamos la base, que oye y entiende la petición. Tras probarla con frases "
    "coloquiales, subimos el umbral de 0,5 a 0,7.\n"
    "- **S2.** ¿Me están timando? se parecía demasiado a la carta, porque también consistía en leer "
    "precios, así que la descartamos.\n"
    "- **S2.** Propusimos algo relacionado con los aeropuertos: el momento de estrés del control de "
    "seguridad, cuando el viajero deja sus cosas en la bandeja del escáner. Lo aprobó y a partir de ahí "
    "seguimos con la maleta en la cinta y el control. Nos dijo que podíamos usar un detector específico, "
    "ya que el YOLO de clase no reconoce una cartera ni unas llaves.\n"
    "- **S2.** Nos pidió un código más simple: la carta pasó de 1.062 a 745 líneas.\n"
    "- **08/12.** El álbum del viaje se convierte en ¿Dónde estoy?: al álbum le faltaba un modelo de IA y"
    " GeoCLIP lo aporta.\n"
    "- **S3 · 10/12.** Nos recomendó tener tres funcionalidades muy distintas antes que cuatro regulares."
    " Quitamos la maleta en la cinta, que repetía los modelos del control.\n"
    "- **S3.** Nos sugirió añadir a la carta un modelo pequeño extra. Añadimos SD 3.5, que dibuja el "
    "plato que elige el viajero.\n"
    "- **10/12.** En la S2 nos comentó que usar vídeo sube la nota. Lo añadimos a ¿Dónde estoy?, que es "
    "donde aporta algo: varios ángulos del mismo sitio."
)

TEXTO_ARQUITECTURA = (
    "Whisper transcribe la voz y Qwen2.5 decide qué funcionalidad se pide. Si ninguna opción llega a 0,7,"
    " Unlost pregunta en lugar de arriesgarse. Cada funcionalidad analiza la imagen con sus modelos y el "
    "código toma la decisión final según el perfil. La respuesta se da por voz y sobre la imagen marcada."
)

PARTES = [("La base", "1-base"), ("La carta", "2-carta"), ("¿Dónde estoy?", "3-donde"),
          ("El control", "4-control")]


def arquitectura(raiz: Path) -> str:
    return "## 2. Arquitectura\n\n" + imagen(raiz / ARQUITECTURA, "La arquitectura de Unlost") + \
        "\n\n" + TEXTO_ARQUITECTURA


def como_esta_hecho(raiz: Path) -> str:
    cuadernos = "\n".join(f"- {nombre}: {enlace_evidencia(cuaderno)}" for nombre, cuaderno in PARTES)
    archivos = len(list((raiz / "unlost").glob("[!_]*.py")))
    return (
        "## 3. Metodología\n"
        "\n"
        "Cada parte se probó en Colab con su cuaderno, ejecutado y guardado en `evidencias/`:\n"
        "\n"
        f"{cuadernos}\n"
        "\n"
        f"El código está en [GitHub]({REPO}): {archivos} archivos `.py` en `unlost/`, cada uno con sus tests. "
        "Este cuaderno no está escrito a mano: lo genera `scripts/exportar_notebook.py` a partir de esos archivos.\n"
        "\n"
        "Trabajamos con OpenSpec. Cada cambio tiene su propuesta, sus specs y sus tareas. Cada tarea lleva su "
        "test y su commit. Lo probado y lo descartado está en `docs/decisiones.md`.\n"
        "\n"
        + imagen(raiz / FLUJO, "Cómo trabajamos con OpenSpec")
    )


def portada(raiz: Path) -> list[str]:
    """Los textos de antes de la preparación: la portada, cómo llegamos, la arquitectura y cómo está hecho."""
    return [PORTADA, HISTORIA, arquitectura(raiz), como_esta_hecho(raiz)]
