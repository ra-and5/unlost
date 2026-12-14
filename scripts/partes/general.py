"""Lo del cuaderno de entrega que no es de ninguna parte: la portada, con el
formato del cuaderno de la asignatura (título, unas líneas, el pipeline, la
entrada y la salida, y la historia)."""

from pathlib import Path

from partes.comun import imagen

DIAGRAMA = Path("docs") / "entrega" / "diagrama.jpg"

PORTADA = (
    "# 🧳 Unlost · never lost in translation\n"
    "\n"
    "Unlost es un asistente de viaje para unas gafas de realidad aumentada. El viajero habla, las gafas "
    "miran y Unlost contesta en voz, según su perfil. Hace tres cosas: lee una carta, dice dónde estás y "
    "revisa la bandeja del control. Los modelos oyen y miran, y el código decide. Si no está seguro, "
    "pregunta.\n"
    "\n"
    "- **Entrada:** audio + foto o vídeo + el perfil del viajero (idioma, alergias, dieta y presupuesto).\n"
    "- **Salida:** la imagen marcada, la respuesta por voz y una línea en `registro.jsonl` con el porqué."
)

HISTORIA = (
    "## 🧭 Cómo llegamos aquí\n"
    "\n"
    "- **26/11.** Propuesta: la carta, los paneles de la estación y ¿me están timando? Salen los dos "
    "últimos: otra vez leer texto.\n"
    "- **04/12.** Cuatro funcionalidades: la carta, la maleta en la cinta, haz la maleta y el álbum del "
    "viaje.\n"
    "- **08/12.** El álbum pasa a ¿dónde estoy? y haz la maleta, al control de seguridad.\n"
    "- **10/12.** Tras el seguimiento S3, sale la cinta y el vídeo pasa a ¿dónde estoy?\n"
    "- **12-14/12.** La carta dibuja el plato elegido, y cada parte se prueba en Colab."
)


def portada(raiz: Path) -> list[str]:
    """Los textos de la portada: el título con la entrada y la salida, el pipeline y la historia."""
    return [PORTADA, imagen(raiz / DIAGRAMA, "El pipeline de Unlost"), HISTORIA]
