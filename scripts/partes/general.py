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
    "Unlost es un asistente de viaje para unas gafas de realidad aumentada. El viajero habla, las gafas "
    "miran y Unlost contesta en voz, según su perfil. Lee la carta, dice dónde estás y revisa la bandeja "
    "del control.\n"
    "\n"
    "- **Entrada:** audio + foto o vídeo + el perfil del viajero (idioma, alergias, dieta y presupuesto).\n"
    "- **Salida:** la imagen marcada, la respuesta por voz y una línea en `registro.jsonl` con el porqué."
)

HISTORIA = (
    "## 1. Evolución del proyecto\n"
    "\n"
    "Lo que dijo el profesor en cada seguimiento y lo que cambió.\n"
    "\n"
    "- **S1 · 26/11.** Propusimos la carta, los paneles de la estación y ¿me están timando? Le gustó la "
    "carta. Los paneles se quedaron como un caso de la carta.\n"
    "- **S2 · 03/12.** La base oye y entiende. Tras probarla con jerga, el umbral sube de 0,5 a 0,7.\n"
    "- **S2.** El timo se parecía demasiado a la carta, otra vez leer precios. Salió.\n"
    "- **S2.** Propusimos algo relacionado con los aeropuertos: el momento de estrés del control de "
    "seguridad, cuando dejas tus cosas en la bandeja del escáner. Lo aprobó y a partir de ahí seguimos con "
    "la maleta en la cinta y el control. Valía un detector específico, porque el YOLO de clase no "
    "conoce una cartera ni unas llaves.\n"
    "- **S2.** Nos pidió código más simple: la carta pasó de 1.062 a 745 líneas.\n"
    "- **08/12.** El álbum pasa a ¿dónde estoy?: le faltaba un modelo de IA, y GeoCLIP lo es.\n"
    "- **S3 · 10/12.** Prefería tres funcionalidades muy distintas antes que cuatro regulares. Sale la "
    "cinta, que repetía los modelos del control.\n"
    "- **S3.** A la carta le faltaba un modelo pequeño extra. SD 3.5 dibuja el plato que elige el viajero.\n"
    "- **10/12.** En la S2 nos dijo que el vídeo da más nota. Va en ¿dónde estoy?, la única parte donde "
    "aporta: varios ángulos del mismo sitio."
)

TEXTO_ARQUITECTURA = (
    "Whisper pasa la voz a texto y Qwen2.5 elige la parte. Si no llega a 0,7, Unlost pregunta. Cada parte "
    "mira con sus modelos y el código decide con el perfil. La respuesta sale en voz y en la imagen marcada."
)

PARTES = [("🎙️ La base", "1-base"), ("🍝 La carta", "2-carta"), ("🗺️ ¿Dónde estoy?", "3-donde"),
          ("🛂 El control", "4-control")]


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
        "Este cuaderno no se escribe a mano. Lo genera `scripts/exportar_notebook.py` con esos archivos.\n"
        "\n"
        "Trabajamos con OpenSpec. Cada cambio tiene su propuesta, sus specs y sus tareas. Cada tarea lleva su "
        "test y su commit. Lo probado y lo descartado está en `docs/decisiones.md`.\n"
        "\n"
        + imagen(raiz / FLUJO, "Cómo trabajamos con OpenSpec")
    )


def portada(raiz: Path) -> list[str]:
    """Los textos de antes de la preparación: la portada, cómo llegamos, la arquitectura y cómo está hecho."""
    return [PORTADA, HISTORIA, arquitectura(raiz), como_esta_hecho(raiz)]
