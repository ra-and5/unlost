"""Lo del cuaderno de entrega que no es de ninguna parte: la portada, con el
formato del cuaderno de la asignatura (título, unas líneas, la entrada y la
salida), y tres bloques antes de la preparación: cómo llegamos aquí, la
arquitectura final y cómo está hecho."""

from pathlib import Path

from partes.comun import REPO, enlace_evidencia, imagen

ARQUITECTURA = Path("docs") / "entrega" / "arquitectura.jpg"
FLUJO = Path("docs") / "entrega" / "openspec.jpg"

PORTADA = """# Unlost: asistente de viaje multimodal para gafas de realidad aumentada

*Never lost in translation*

Unlost es un asistente de viaje para gafas de realidad aumentada. El viajero habla, las gafas ven lo que tiene delante y Unlost contesta por voz según su perfil.

Hace tres cosas: leer una carta, decir dónde estás y revisar la bandeja del control de seguridad.

- **Entrada:** audio + foto o vídeo + el perfil del viajero (idioma, alergias, dieta y presupuesto).
- **Salida:** la imagen marcada, la respuesta por voz y una línea en `registro.jsonl` con el porqué.
- **Dónde corre:** en Colab con una GPU T4. Los ocho modelos van en local. Solo salen a internet la voz (gTTS), el cambio de moneda (Frankfurter) y el nombre del sitio (Nominatim)."""

MAPA = """## Mapa del cuaderno

| Sección | Qué hace | Celdas de código | Sale de |
|---|---|---|---|
| [1-3. Evolución, arquitectura y metodología](#scrollTo=historia) | Cómo llegamos aquí, el pipeline y cómo trabajamos | Ninguna | `scripts/partes/general.py` |
| [4. Preparación del entorno](#scrollTo=preparacion) | Deja Colab listo para ejecutar | 4: el token de SD 3.5, instalar, pedir los ejemplos y las funciones que enseñan cada ejemplo | `scripts/partes/comun.py` |
| [5. Código fuente](#scrollTo=codigo) | Todo Unlost, tal cual está en el repo | 14: un archivo por celda | `unlost/*.py` |
| [6. Comprensión de la petición](#scrollTo=base) | Oye al viajero y elige qué funcionalidad pide | 7: cinco ejemplos, los otros diez audios en una tabla y las métricas | `voz.py`, `clasificador.py`, `registro.py`, `asistente.py` |
| [7. Lectura de la carta](#scrollTo=carta) | Pinta cada plato según el perfil y dibuja el que elijas | 8: la carta preparada y su plato con cada perfil, tres cartas reales y las métricas | `lectura_carta.py`, `carta.py`, `cambio.py`, `imagen.py`, `plato.py` |
| [8. Localización](#scrollTo=donde) | Dice dónde estás con una foto o un vídeo | 7: cuatro fotos, las dos mitades del vídeo y las métricas | `donde.py` |
| [9. Control de seguridad](#scrollTo=control) | Avisa de lo que falta en la bandeja | 5: dos parejas de antes y después, y las métricas | `owl.py`, `vectores.py`, `control.py` |
| [10. Conclusiones](#scrollTo=conclusiones) | Lo que funciona, lo que no y lo que haríamos después | Ninguna | `scripts/partes/general.py` |

El código está en `unlost/`. El texto de cada parte está en `scripts/partes/`, y `scripts/exportar_notebook.py` lo junta todo en este cuaderno."""

HISTORIA = """## 1. Evolución del proyecto

Qué nos dijo el profesor en cada seguimiento y qué cambiamos.

- **S1 · 26/11.** Propusimos la carta, los paneles de la estación y ¿me están timando? Le convenció la carta. Los paneles pasaron a ser un caso más de la carta.
- **S2 · 03/12.** Presentamos la base, que oye y entiende la petición. Con frases coloquiales fallaba, así que subimos el umbral de 0,5 a 0,7.
- **S2.** ¿Me están timando? también era leer precios, como la carta. La descartamos.
- **S2.** Propusimos el control de seguridad del aeropuerto, cuando dejas tus cosas en la bandeja del escáner. Lo aprobó, y de ahí salieron la maleta en la cinta y el control. Nos dijo que podíamos usar un detector específico, porque el YOLO de clase no conoce una cartera ni unas llaves.
- **S2.** Nos pidió un código más simple. La carta pasó de 1.062 a 745 líneas.
- **08/12.** El álbum del viaje pasa a ser ¿Dónde estoy? Al álbum le faltaba un modelo de IA, y GeoCLIP lo pone.
- **S3 · 10/12.** Mejor tres funcionalidades muy distintas que cuatro regulares. Quitamos la maleta en la cinta, que repetía los modelos del control.
- **S3.** Nos sugirió añadir a la carta un modelo pequeño extra. Añadimos SD 3.5, que dibuja el plato que elige el viajero.
- **10/12.** En la S2 nos dijo que el vídeo sube nota. Lo pusimos en ¿Dónde estoy?, donde aporta algo: varios ángulos del mismo sitio."""

TEXTO_ARQUITECTURA = """Whisper pasa la voz a texto y Qwen2.5 decide qué funcionalidad se pide. Si ninguna opción llega a 0,7, Unlost pregunta. Cada funcionalidad mira la imagen con sus modelos y el código decide según el perfil. La respuesta sale por voz y sobre la imagen marcada.

**La regla de todo el pipeline: los modelos interpretan y el código decide.** Los modelos oyen, leen, sitúan y detectan. Lo que afecta al viajero lo decide el código, con reglas y umbrales que podemos explicar y probar: si puede comer un plato, si nos fiamos de una ubicación, si falta algo en la bandeja. Si no está seguro, lo dice. Y si falla, falla hacia el lado seguro: un plato dudoso sale gris y no verde, y una ubicación dudosa no se da.

| Funcionalidad | Tipo de modelo | Modelos |
|---|---|---|
| Comprensión de la petición | Voz a texto, LLM y texto a voz | Whisper small, Qwen2.5-1.5B-Instruct, gTTS |
| Lectura de la carta | Visión y lenguaje (VLM) y difusión | Qwen3-VL-4B-Instruct, SD 3.5 Medium |
| Localización | Geolocalización por imagen, también con vídeo | GeoCLIP |
| Control de seguridad | Detección de vocabulario abierto y vectores de imagen | OWLv2, CLIP, DINOv2 |

Los modelos grandes no caben a la vez en los 15 GB de la T4. Por eso Qwen3-VL y SD 3.5 se cargan solo cuando hacen falta y se liberan al acabar.

**Generalización.** Nada está hecho a medida de los ejemplos.
- **La carta** no depende del idioma ni de la maquetación: Qwen3-VL ve la página entera, y los alérgenos se traducen con los números del reglamento europeo, iguales en toda la UE.
- **La localización** no usa una lista de sitios: GeoCLIP sitúa una foto de cualquier parte del mundo.
- **El control** busca los objetos por su nombre, así que vale para cualquier cosa de la bandeja.
- **El perfil** cambia la respuesta sin tocar el código: con la misma carta, Lucía y Tom ven colores distintos.

Lo probamos con cartas reales de Roma, con fotos y vídeo nuestros que no están en internet y con audios grabados sin mirar las frases de la pregunta."""

CONCLUSIONES = """## 10. Conclusiones

- **Lo que funciona.** Las tres funcionalidades van de principio a fin en una T4. Contestan por voz en el idioma del viajero y dejan en `registro.jsonl` qué oyeron, qué eligieron y por qué.
- **Lo que más nos enseñó: medir antes de cambiar de modelo.** Un LLM mayor no arregló la carta, porque el problema era el OCR. La probabilidad de GeoCLIP no servía para dudar, pero la distancia entre sus puntos sí.
- **Lo que no funciona tan bien.** El clasificador de 1,5B junta la maleta con el control. El vídeo no ayuda en sitios sin nada propio. Leer una carta grande tarda más de siete minutos.
- **Lo que haríamos después.** Probar un clasificador mayor, medir los umbrales del control con más bandejas y probar cartas en otros alfabetos, como el chino. Lo aparcamos para entregar tres funcionalidades bien probadas."""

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
        "Trabajamos guiados por especificaciones, con OpenSpec.\n"
        "- Cada funcionalidad empieza como una historia de usuario con criterios de aceptación.\n"
        "- De ahí salen la propuesta, el diseño (con lo que descartamos) y las tareas.\n"
        "- Cada tarea lleva su test y su commit.\n"
        "- Cada parte se prueba en Colab con fotos, vídeos y audios nuestros antes de unirla.\n"
        "\n"
        "Si una prueba salía mal, no retocábamos los ejemplos para que pasara. Lo apuntábamos como límite o "
        "cambiábamos el diseño.\n"
        "\n"
        + imagen(raiz / FLUJO, "Cómo trabajamos con OpenSpec") + "\n"
        "\n"
        f"El código son {archivos} archivos `.py` en `unlost/`, cada uno con sus tests. Los tests corren sin GPU, "
        "con dobles en lugar de los modelos. Este cuaderno no está escrito a mano: lo genera "
        "`scripts/exportar_notebook.py` desde esos archivos. Así, el código que corre aquí es el mismo que pasa "
        "los tests.\n"
        "\n"
        "Todo lo necesario para evaluar Unlost está en este cuaderno. Como extra, en "
        f"[GitHub]({REPO}) están los cuadernos de cada parte ya ejecutados, con todas las pruebas:\n"
        "\n"
        f"{cuadernos}"
    )


def portada(raiz: Path) -> list[str]:
    """Los textos de antes de la preparación: la portada, el mapa, cómo llegamos, la arquitectura y cómo está hecho."""
    return [PORTADA, MAPA, HISTORIA, arquitectura(raiz), como_esta_hecho(raiz)]
