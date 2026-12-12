"""La base: oír, entender qué se pide y contestar. Su cuaderno solo usa Whisper
y Qwen2.5-1.5B, así que se puede probar sin GPU."""

import json
from pathlib import Path

from partes.comun import NOMBRES, ancla, celda_codigo, celda_markdown, llamada_ver_ejemplo, nombre_en_ejemplos

TITULO = "La base"
ANCLA = "base"
ANEXO = "A"
PAQUETES = []
GPU = False

# Sus audios y fotos, en la carpeta de su cuaderno. El JSON se queda en ejemplos/.
CARPETA = "1-base"
EJEMPLOS = Path("ejemplos") / "ejemplos.json"
LIBRES = Path("ejemplos") / "libres.json"  # sin frase, el audio va sin la carpeta delante y está en CARPETA

# Los audios de la parte principal, uno por cosa que sabe hacer la base. Los demás van al anexo.
PRINCIPALES = [
    "ejemplos/1-base/c1_que_puedo_comer.wav",
    "ejemplos/1-base/c4_what_can_i_eat.wav",
    "ejemplos/1-base/c3_mira_la_bandeja.wav",
    "ejemplos/1-base/c10_donde_estoy.wav",
    "ejemplos/1-base/c5_que_tiempo_hace.wav",
]

COMO_FUNCIONA = (
    "Whisper small pasa la voz a texto con el idioma del perfil. Qwen2.5-1.5B-Instruct puntúa la primera "
    "palabra de cada opción (carta, control, donde o ninguna) y el código las convierte en seguridades que "
    "suman 1. Si la mejor llega a 0,7, Unlost la elige. Si no, pregunta en vez de hacer nada por su cuenta. "
    "gTTS contesta en voz, y cada petición deja una línea en `registro.jsonl` con lo que oyó, lo que eligió, "
    "con qué seguridad y por qué.\n\n"
    "Lucía habla español, es celíaca y vegetariana y tiene 15 € por plato. Tom habla inglés, tiene alergia "
    "a los frutos secos y 12 £ por plato. Aquí aún no hay foto, así que cuando Unlost elige una funcionalidad "
    "la pide."
)

PROBLEMAS = (
    "#### Problemas y cómo los resolvimos\n\n"
    "1. **Tiraba hacia la carta.** Sumando lo que puntuaba cada palabra salieron 6 de 9 criterios y 1 de 5 "
    "en la prueba a ciegas. Puntuar solo la primera palabra dio lo mismo, y se quedó por ser más simple.\n"
    "2. **Ejemplos resueltos en la pregunta.** Con frases ya clasificadas (ninguna de la demo ni de la "
    "prueba a ciegas) subió a 8 de 9 y 3 de 5.\n"
    "3. **Si no está seguro, pregunta.** Por debajo de 0,7 Unlost no actúa. Tras la S3 quitamos la cinta, "
    "y la pregunta quedó con ocho frases resueltas y tres funcionalidades."
)

NOTA_CLASIFICADOR_DEMO = (
    "**Sin la cinta.** Desde el 10/12 Unlost elige entre la carta, el control y dónde estoy. «¿Ya sale mi "
    "maleta?» (criterio 2) y «Mira mi maleta» (criterio 6) son cosas que Unlost no hace, así que tendrían que "
    "salir ninguna y contestar «Eso no lo sé hacer».\n\n"
    "**Límite conocido. La maleta sale control.** En Colab el 12/12, el criterio 2 salió control con 0,96 y "
    "el 6 con 0,77, y «Where am I?» salió duda (donde 0,63). Sin la cinta, el modelo de 1,5B junta la maleta "
    "con el control, y con tanta seguridad que el umbral no lo frena. Sin foto, Unlost solo pide mirar la "
    "bandeja y no hace nada por su cuenta. No añadimos frases de equipaje a la pregunta para que salgan "
    "estos dos criterios."
)
LIMITE_CLASIFICADOR_CIEGAS = (
    "**Límite conocido del clasificador.** En Colab el 08/12, cuando todavía estaba la cinta, la prueba "
    "a ciegas bajó de 3 de 5 a 1 de 5. libre_2 («Me están choriendo») sale carta en vez de ninguna. libre_3, "
    "libre_4 («¿Eres del Barça o del Madrid?») y libre_5 salen duda, y libre_5 esperaba carta. Con más "
    "opciones el modelo de 1,5B duda más. El 12/12, sin la cinta, sigue en 1 de 5. libre_2 pasa a duda, "
    "y libre_3 («Do I have everything in my suitcase?») pasa a control con 0,99, por la maleta. Cuando duda, "
    "Unlost pregunta y no hace nada por su cuenta, que es el fallo seguro. No retocamos los ejemplos de la "
    "pregunta para que salga la prueba."
)


def ejemplos(raiz: Path) -> list[dict]:
    return json.loads((raiz / EJEMPLOS).read_text(encoding="utf-8"))


def libres(raiz: Path) -> list[dict]:
    return json.loads((raiz / LIBRES).read_text(encoding="utf-8"))


def archivos(raiz: Path) -> list[str]:
    return [nombre_en_ejemplos(e["audio"]) for e in ejemplos(raiz)] + [f"{CARPETA}/{l['audio']}" for l in libres(raiz)]


def celdas_del_criterio(ejemplo: dict) -> list[dict]:
    return [
        celda_markdown(f"#### Criterio {ejemplo['criterio']} · {NOMBRES[ejemplo['perfil']]} dice «{ejemplo['frase']}»"),
        celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], ejemplo["esperado"], ejemplo.get("imagen"))),
    ]


def principal(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(
        ancla(ANCLA) + "## La base. Oír, entender qué se pide y contestar\n\n" + COMO_FUNCIONA + "\n\n" + NOTA_CLASIFICADOR_DEMO)]
    por_audio = {e["audio"]: e for e in ejemplos(raiz)}
    for audio in PRINCIPALES:
        celdas += celdas_del_criterio(por_audio[audio])
    celdas.append(celda_markdown(
        PROBLEMAS + "\n\n**Límites.** Con frases que no se usaron al programarlo acierta menos y duda más, y "
        "cuando duda pregunta, que es el fallo seguro. Sin la cinta, la maleta sale control con mucha "
        f"seguridad (criterios 2 y 6), y Unlost pide mirar la bandeja.\n\n[→ Anexo {ANEXO}. La base a fondo](#anexo-{ANEXO.lower()}), "
        "con todos los criterios y la prueba a ciegas"))
    return celdas


def a_fondo(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(
        ancla(f"anexo-{ANEXO.lower()}") + f"## Anexo {ANEXO}. La base a fondo\n\n[↩ volver a la base](#{ANCLA})\n\n"
        "### Los demás criterios\n\nLos criterios de aceptación de elegir funcionalidad que no salen en la parte principal.")]
    for ejemplo in ejemplos(raiz):
        if ejemplo["audio"] not in PRINCIPALES:
            celdas += celdas_del_criterio(ejemplo)
    celdas.append(celda_markdown(
        "### Prueba a ciegas\n\n"
        "Audios grabados sin frase escrita en ningún sitio. Lo que dice cada uno solo lo sabe Whisper, así "
        "que aquí se ve si Unlost acierta con frases que no se usaron al programarlo.\n\n" + LIMITE_CLASIFICADOR_CIEGAS))
    for numero, libre in enumerate(libres(raiz), start=1):
        audio = (LIBRES.parent / CARPETA / libre["audio"]).as_posix()
        celdas.append(celda_markdown(f"#### Libre {numero} · {NOMBRES[libre['perfil']]}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(audio, libre["perfil"], libre["esperado"])))
    return celdas
