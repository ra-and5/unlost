"""Lo del cuaderno de entrega que no es de ninguna parte: la portada, la historia,
el índice, el resumen y «Para profundizar»."""

from pathlib import Path

from partes.comun import enlace

REPO = "https://github.com/ra-and5/unlost"
COLAB = "https://colab.research.google.com/github/ra-and5/unlost/blob/main"
DIAGRAMA = Path("docs") / "entrega" / "diagrama.jpg"

PORTADA = (
    "# Unlost\n\n"
    "*Never lost in translation.* Asistente de viaje para gafas de realidad aumentada. Escucha lo que pide "
    "el viajero, mira lo que ven las gafas y le contesta en voz, en su idioma y pensando en su perfil.\n\n"
    "Unlost hace tres cosas. Lee una carta y dice qué puede pedir cada uno, dice dónde estás a partir de una foto "
    "o un vídeo y, en el control del aeropuerto, comprueba que no te dejas nada en la bandeja. Los modelos oyen, "
    "leen, ubican y detectan, y el código decide con reglas que podemos explicar. Si no está seguro, lo dice y "
    "pregunta.\n\n"
    "![Diagrama de Unlost](attachment:diagrama.jpg)\n\n"
    "**Cómo leerlo.** Cada parte cuenta cómo funciona y con qué modelos, cómo llegamos a lo que hay, sus ejemplos "
    "(cada uno con lo que nos encontramos), sus medidas y sus límites. El código va plegado y se abre con un clic.\n\n"
    "Hay que ejecutarlo con GPU (T4). Se genera con `scripts/exportar_notebook.py` desde el repositorio y no se "
    "edita a mano."
)

HISTORIA = (
    "## De la idea a la entrega\n\n"
    "En otro país lo difícil no es traducir, es saber si puedes comer ese plato con tu alergia, dónde estás sin GPS "
    "o si te dejas algo en la bandeja del aeropuerto. Unlost cambió mucho por el camino. Esto es lo que probamos, "
    "lo que descartamos y por qué.\n\n"
    "| Cuándo | Qué pasó | Por qué |\n"
    "|---|---|---|\n"
    "| 26/11 | Propusimos tres funcionalidades: la carta sin sustos, ¿por dónde voy? (los paneles de estaciones y "
    "aeropuertos) y ¿me están timando? (casas de cambio y precios trampa) | Un asistente para cualquier viaje, en "
    "cualquier idioma |\n"
    "| 26/11 | Fuera los paneles | El profesor nos dijo que eran casi lo mismo que la carta: otra vez leer y traducir |\n"
    "| 02/12 | Entra haz la maleta: con el perfil y el destino, lo que hace falta y lo que ya está en la cama | "
    "Detectar objetos es otra técnica que leer texto |\n"
    "| 03/12 | Fuera ¿me están timando? | Se parecía demasiado a la carta: otra vez leer precios |\n"
    "| 04/12 | Cuatro funcionalidades: la carta, tu maleta en la cinta, haz la maleta y el álbum del viaje | La "
    "cinta traía vídeo y aeropuertos, una idea del profesor |\n"
    "| 08/12 | El álbum pasa a ¿dónde estoy? y haz la maleta, al control de seguridad | Al álbum le faltaba un modelo "
    "de IA, y GeoCLIP lo es. Comparar la bandeja antes y después del escáner es lo que hablamos con el profesor |\n"
    "| 09/12 | La carta la lee Qwen3-VL | El OCR no servía con cartas reales |\n"
    "| 10/12 | Fuera la cinta. El vídeo pasa a ¿dónde estoy? | En el seguimiento, el profesor pidió tres "
    "funcionalidades bien distintas, y la cinta repetía los modelos del control |\n"
    "| 12/12 | La carta dibuja con SD 3.5 el plato verde que pide el viajero | Una imagen orientativa antes de "
    "pedirlo, que nunca cambia un color |\n"
    "| 12-14/12 | Cada parte, probada en Colab con su propio cuaderno | Para probar una pieza sin cargar las "
    "demás ni gastar el cupo de GPU de Colab |"
)

RESUMEN = (
    "## En resumen\n\n"
    "En las tres funcionalidades el modelo mira y el código decide, con reglas y umbrales que se pueden "
    "explicar.\n\n"
    "| Parte | Lo que hace el modelo | Lo que decide el código |\n"
    "|---|---|---|\n"
    "| La base | Whisper pasa la voz a texto y Qwen2.5-1.5B puntúa cada opción | Elige si la seguridad llega a 0,7 y, si no, pregunta |\n"
    "| La carta | Qwen3-VL-4B copia los platos de la foto en JSON | Traduce los alérgenos con el Reglamento (UE) 1169/2011 y pinta los colores |\n"
    "| ¿Dónde estoy? | GeoCLIP da los 3 puntos más probables y Nominatim pone nombre al primero | Duda si los puntos se separan más de 25 km |\n"
    "| El control | OWLv2 dice dónde hay objetos, CLIP qué es cada uno y DINOv2 si es el mismo | Verde desde 0,45 de parecido, rojo por debajo de 0,35 y gris en medio |\n\n"
    "Lo que dice Unlost son frases fijas que escribimos nosotros, en español y en inglés. La única línea que "
    "viene del modelo es «típico de…» en la carta. Cada petición deja en `registro.jsonl` lo que oyó, lo "
    "que eligió, con qué seguridad, qué modelos usó y por qué contestó lo que contestó."
)

T4 = (
    "### La T4, memoria y tiempos\n\n"
    "Lo medido en Colab con una T4 de 15 GB.\n\n"
    "| Qué | Medida | Cuándo |\n"
    "|---|---|---|\n"
    "| La carta, ¿dónde estoy? y el control en la misma sesión | Cabe, sin errores | 09/12 |\n"
    "| Qwen3-VL-4B en float16 | Unos 9 GB de los 15. Se carga solo al pedir la carta y se libera al acabar | 09/12 |\n"
    "| Cargar Qwen3-VL-4B | 108 s la primera vez y unos 31 s las demás | 09/12 |\n"
    "| Leer una carta | De 46 s (la preparada) a 7 min 24 s (Rione 13). El cartel del metro, 3 s | 09/12 y 14/12 |\n"
    "| Dibujar un plato con SD 3.5 Medium | El primero 174 s, porque carga el modelo, y el segundo 52 s | 14/12 |\n"
    "| Cargar Qwen2.5 para comparar | 1,5B en 7 s, 3B en 108 s y 7B en 4 bits en 406 s | 07/12 |\n\n"
    "La T4 no tiene bfloat16, por eso Qwen3-VL va en float16. No lo cargamos en 4 bits porque no hacía falta por "
    "memoria y añadía otra biblioteca."
)

TRABAJO = (
    "### Cómo trabajamos\n\n"
    "- **Una historia con criterios por funcionalidad.** Antes de programar, qué ve, qué oye, qué decide y qué "
    "contesta Unlost, con los casos en los que tiene que decir que no lo sabe.\n"
    "- **OpenSpec.** Cada cambio tiene su propuesta, su diseño con los supuestos, sus requisitos con escenarios y sus "
    "tareas (`openspec/`). Una tarea, un test y un commit.\n"
    "- **Tests con modelos de mentira.** Las reglas se prueban en el portátil sin cargar ningún modelo (`tests/`), y "
    "los modelos de verdad, en Colab con fotos y audios nuestros.\n"
    "- **Un cuaderno por parte.** Para probar una pieza sin cargar las demás. Este cuaderno y esos salen del mismo "
    "código.\n"
    "- **Registro de cada petición.** `registro.jsonl` guarda por qué Unlost contestó lo que contestó, y las "
    "decisiones con sus pruebas están en `docs/decisiones.md`.\n"
    "- **Una rama de trabajo a la vez**, que sale de `main` con su PR y se une antes de abrir otra."
)

EVIDENCIAS = ["1-base", "2-carta", "3-donde", "4-control"]


def para_profundizar() -> str:
    filas = [f"| {titulo} | [`evidencias/{n}.ipynb`]({REPO}/blob/main/evidencias/{n}.ipynb) | "
             f"[Abrir en Colab]({COLAB}/evidencias/{n}.ipynb) |"
             for n, titulo in zip(EVIDENCIAS, ["La base", "La carta sin sustos", "¿Dónde estoy?", "El control de seguridad"])]
    return (
        "## Para profundizar\n\n"
        f"Todo el proyecto está en el repositorio [ra-and5/unlost]({REPO}): el código de `unlost/` con sus tests, "
        "las decisiones con sus pruebas (`docs/decisiones.md`) y los cambios de OpenSpec.\n\n"
        "**Los cuadernos por partes, ejecutados.** Cada parte tiene su cuaderno de trabajo, ejecutado en Colab, con "
        "todos sus ejemplos y las pruebas de antes (el intento con Qwen 1.5B, la tabla de frases o el registro "
        "completo de una petición). Son un extra: este cuaderno se entiende sin abrirlos.\n\n"
        "| Parte | En GitHub | En Colab |\n|---|---|---|\n" + "\n".join(filas) + "\n\n" + T4 + "\n\n" + TRABAJO
    )


def indice(piezas: list) -> str:
    partes = [("historia", "De la idea a la entrega"), ("preparacion", "Preparación"), ("codigo", "El código")]
    partes += [(p.ANCLA, p.TITULO) for p in piezas] + [("resumen", "En resumen"), ("profundizar", "Para profundizar")]
    return "### Índice\n\n" + "\n".join(f"{n}. {enlace(titulo, destino)}" for n, (destino, titulo) in enumerate(partes, start=1))
