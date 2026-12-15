"""La base: oír, entender qué se pide y contestar. Su cuaderno solo usa Whisper
y Qwen2.5-1.5B, así que se puede probar sin GPU."""

import json
from pathlib import Path

from partes.comun import (NOMBRES, celda_codigo, celda_markdown, enlace, enlace_evidencia, imagen,
                          llamada_ver_ejemplo, nombre_en_ejemplos)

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
# Where am I? va aquí porque duda y pregunta, que es el fallo seguro de Unlost.
PRINCIPALES = [
    "ejemplos/1-base/c1_que_puedo_comer.wav",
    "ejemplos/1-base/c4_what_can_i_eat.wav",
    "ejemplos/1-base/c3_mira_la_bandeja.wav",
    "ejemplos/1-base/c5_que_tiempo_hace.wav",
    "ejemplos/1-base/c14_where_am_i.wav",
]

COMO_FUNCIONA = (
    "Whisper small pasa la voz a texto con el idioma del perfil. Qwen2.5-1.5B-Instruct puntúa la primera "
    "palabra de cada opción (carta, control, donde o ninguna) y el código las convierte en seguridades que "
    "suman 1. Si la mejor llega a 0,7, Unlost la elige. Si no, pregunta en vez de hacer nada por su cuenta. "
    "gTTS contesta en voz, y cada petición deja una línea en `registro.jsonl` con lo que oyó, lo que eligió, "
    "con qué seguridad y por qué.\n\n"
    "Lucía habla español, es celíaca y vegetariana y tiene 15 € por plato. Tom habla inglés, tiene alergia "
    "a los frutos secos y 12 £ por plato. Aquí aún no hay foto, así que cuando Unlost elige una funcionalidad "
    "la pide.\n\n"
    "**Cómo leer cada ejemplo.** Debajo de la pregunta sale lo que oye Whisper y su WER (el porcentaje de "
    "palabras mal oídas), la seguridad de cada opción, lo que elige con ✓ o ✗, la respuesta en voz y cuánto "
    "tarda cada paso."
)

ASIGNATURA = (
    "### Lo visto en la asignatura\n\n"
    "Unlost es un asistente de voz como los de la Unidad 6. Hace los pasos de un asistente (diapositiva I-30) "
    "y cada decisión sale de la unidad.\n\n"
    "| Paso del asistente | En Unlost | Por qué, con la unidad |\n"
    "|---|---|---|\n"
    "| Palabra de activación y captura | No hay. El audio llega ya grabado | La demo es con audios preparados |\n"
    "| ASR, voz a texto | Whisper small con el idioma del perfil | Sin idioma, Whisper lo adivina con el token de idioma del decoder, y en la primera prueba transcribió en hebreo (II-42, II-43) |\n"
    "| NLU, qué quiere | Qwen2.5-1.5B puntúa carta, control, donde o ninguna | Los asistentes de ahora usan un LLM para la NLU (I-30). No se buscan palabras exactas, así que una palabra mal oída no rompe la orden |\n"
    "| Diálogo y acción | El código elige si la seguridad llega a 0,7 y, si no, pregunta | Es el manejo de errores de Alexa: con confianza baja, pide confirmación (I-33) |\n"
    "| TTS, texto a voz | gTTS, en el idioma del perfil | Es un servicio en la nube, que cuesta latencia y pide internet (II-50). Si falla, Unlost da el texto y lo apunta |\n"
    "| Contexto | El perfil del viajero (idioma, dieta, alergias y presupuesto) | Es el asistente que tiene en cuenta el contexto (I-33) |\n\n"
    "Las seguridades suman 1 porque salen de una softmax (II-30), así que el modelo siempre reparte entre las "
    "opciones que le damos. Por eso entre ellas está «ninguna». Al final del anexo A se mide con las dos "
    "métricas de la unidad para el ASR, el WER y la latencia."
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
    "**Límite conocido. La maleta sale control.** Desde el 10/12 Unlost elige entre la carta, el control y "
    "dónde estoy, sin la cinta de equipajes. «¿Ya sale mi maleta?» (criterio 2) y «Mira mi maleta» "
    "(criterio 6) son cosas que Unlost no hace, así que tendrían que salir ninguna y contestar «Eso no lo sé "
    "hacer». En Colab el 12/12, el criterio 2 salió control con 0,96 y "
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


COMO_LLEGAMOS = (
    "### Cómo llegamos aquí\n\n"
    "El clasificador cambió cada vez que cambiaron las funcionalidades. Lo probamos en Colab con los "
    "criterios y con la prueba a ciegas, y cada vuelta salió de un fallo de la anterior.\n\n"
    "| Fecha | Qué cambió | Criterios | A ciegas | Lo que aprendimos |\n"
    "|---|---|---|---|---|\n"
    "| 03/12 | Tres opciones y umbral de 0,7 | 8 de 9 | 4 de 5 | Con el umbral, una charla de fútbol pasa de carta a duda. Preguntar es el fallo seguro |\n"
    "| 06/12 | Cuatro funcionalidades, sumando lo que puntúa cada palabra | 6 de 9 | 1 de 5 | Tira hacia la carta. Sospechamos que castigaba las opciones largas |\n"
    "| 06/12 | Solo la primera palabra | 7 de 9 | 2 de 5 | La sospecha era falsa: las seguridades salen casi iguales (0,604 frente a 0,608). Se queda por ser más simple |\n"
    "| 06/12 | Ejemplos resueltos en la pregunta (*few-shot*) | 8 de 9 | 3 de 5 | Arregla «preparar la maleta» y «suitcase». Los ejemplos no son frases de la demo ni de la prueba a ciegas |\n"
    "| 12/12 | Sin la cinta, tres funcionalidades | 7 de 10 | 1 de 5 | La maleta sale control con mucha seguridad. No retocamos la pregunta para aprobar |\n\n"
    "Los números de antes del 12/12 son con otras funcionalidades, así que se comparan las vueltas, no las cifras."
)

MEDIDAS = (
    "### Las medidas\n\n"
    "Con todos los audios de este cuaderno ya ejecutados. **WER** (*Word Error Rate*, Unidad 6): palabras "
    "sustituidas, borradas y añadidas entre las palabras de la frase dicha, sin contar mayúsculas, tildes ni "
    "signos. Solo se puede medir en los criterios, porque los audios a ciegas no tienen la frase escrita."
)
TIEMPOS = (
    "**Latencia** (Unidad 6), lo que espera el viajero en cada paso. Hacer es casi nada aquí, porque sin "
    "foto Unlost solo la pide. Hablar depende de la red, porque gTTS es un servicio de Google."
)
MATRIZ = (
    "**Matriz de confusión** de los 15 audios, criterios y a ciegas. Se ve de un vistazo dónde se equivoca. "
    "Lo grave es lo que cae fuera de la diagonal y fuera de la columna duda, porque ahí Unlost actúa sin "
    "deber."
)

CONCLUSION_MEDIDAS = (
    "**Lo que dicen las medidas** (12/12, en un portátil con GPU, no en la T4 de Colab, así que los tiempos "
    "cambian un poco).\n\n"
    "1. **Whisper no es el problema.** WER del 0 % en las 40 palabras de los criterios. Todos los fallos "
    "están en entender, no en oír, así que no hace falta el `initial_prompt` de Whisper.\n"
    "2. **Una vez cargado, contesta en menos de un segundo.** Oír y entender tardan unas décimas, y lo que más "
    "pesa es hablar, porque gTTS va por internet. La primera petición tarda unos 9 s más, por cargar Whisper "
    "y Qwen.\n"
    "3. **Los tres errores graves tienen la misma causa.** Fuera de la diagonal y de la duda solo hay tres "
    "casos, y los tres son una maleta que sale control («¿Ya sale mi maleta?», «Mira mi maleta» y «Do I have "
    "everything in my suitcase?»). La fila débil es ninguna: de 6 audios, 1 acierta, 2 preguntan y 3 se van "
    "al control."
)


def celdas_del_criterio(ejemplo: dict) -> list[dict]:
    return [
        celda_markdown(f"#### Criterio {ejemplo['criterio']} · {NOMBRES[ejemplo['perfil']]} dice «{ejemplo['frase']}»"),
        celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], ejemplo["esperado"], ejemplo.get("imagen"),
                                         frase=ejemplo["frase"])),
    ]


def principal(raiz: Path) -> list[dict]:
    celdas = [celda_markdown("## La base. Oír, entender qué se pide y contestar\n\n" + COMO_FUNCIONA, id=ANCLA),
              celda_markdown(ASIGNATURA)]
    por_audio = {e["audio"]: e for e in ejemplos(raiz)}
    for audio in PRINCIPALES:
        celdas += celdas_del_criterio(por_audio[audio])
    celdas.append(celda_markdown(
        PROBLEMAS + "\n\n**Límites.** Con frases que no se usaron al programarlo acierta menos y duda más, y "
        "cuando duda pregunta, que es el fallo seguro, como con «Where am I?».\n\n" + NOTA_CLASIFICADOR_DEMO
        + "\n\n" + enlace(f"→ Anexo {ANEXO}. La base a fondo", f"anexo-{ANEXO.lower()}") + ", con los demás "
        "criterios, la prueba a ciegas, cómo llegamos aquí y las medidas"))
    return celdas


def a_fondo(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(
        f"## Anexo {ANEXO}. La base a fondo\n\n" + enlace("↩ volver a la base", ANCLA) + "\n\n"
        "### Los demás criterios\n\nLos criterios de aceptación de elegir funcionalidad que no salen en la parte principal.",
        id=f"anexo-{ANEXO.lower()}")]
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
    celdas.append(celda_markdown(
        "### Un registro completo\n\nLo que guarda `registro.jsonl` de la última petición, el libre 5. Cada "
        "petición deja una línea así, con lo que oyó, la seguridad de cada opción, los modelos, el motivo, la "
        "respuesta y cuánto tardó cada paso."))
    celdas.append(celda_codigo("ver_registro()"))
    celdas.append(celda_markdown(COMO_LLEGAMOS))
    celdas.append(celda_markdown(MEDIDAS))
    celdas.append(celda_codigo(f"ver_wer({CARPETA!r})"))
    celdas.append(celda_markdown(TIEMPOS))
    celdas.append(celda_codigo(f"ver_tiempos({CARPETA!r})"))
    celdas.append(celda_markdown(MATRIZ))
    celdas.append(celda_codigo(f"ver_matriz({CARPETA!r})"))
    celdas.append(celda_markdown(CONCLUSION_MEDIDAS))
    return celdas


# El cuaderno de entrega, con el formato del de la asignatura

INTRO_ENTREGA = """## 6. Comprensión de la petición (Whisper + Qwen2.5)

Es la base de Unlost: oye al viajero, entiende qué pide y le contesta. Sigue los pasos de un asistente de voz de la Unidad 6.

| Paso | En Unlost | Por qué así |
|---|---|---|
| Voz a texto (ASR) | Whisper `small`, con el idioma del perfil | El `base` del cuaderno de clase transcribió «¿Qué hayan la imagen?». Sin idioma, Whisper lo adivina, y en la primera prueba transcribió en hebreo |
| Qué pide (NLU) | Qwen2.5-1.5B-Instruct puntúa carta, control, donde o ninguna | No busca palabras exactas, así que entiende formas de pedirlo que no hemos previsto y las erratas de Whisper |
| Decidir | El código elige la opción si llega a 0,7. Si no, pregunta | Con poca confianza, un asistente pide confirmación en vez de actuar |
| Contestar (TTS) | gTTS, en el idioma del perfil | Voz natural en muchos idiomas. A cambio, necesita internet y añade latencia |
| Contexto | El perfil: idioma, dieta, alergias y presupuesto | La misma pregunta tiene una respuesta distinta para cada viajero |

**Cómo decide el LLM.** No le dejamos escribir la respuesta. Le hacemos una pregunta cerrada y miramos la probabilidad que da al primer token de cada opción. Una softmax sobre esas cuatro puntuaciones da seguridades que suman 1.
- La pregunta lleva ocho frases ya resueltas (*few-shot*), dos por opción. No son de la demo ni de la prueba a ciegas, para no darle la respuesta de lo que evaluamos.
- Hace falta la opción «ninguna», porque el modelo siempre reparte entre las opciones que le damos.
- La pregunta está en `clasificador.py` (sección 5).

**Los perfiles.** Lucía habla español, es celíaca y vegetariana y tiene 15 € por plato. Tom habla inglés, es alérgico a los frutos secos y tiene 12 £.

Debajo de cada audio sale lo que oye Whisper (con su WER), la seguridad de cada opción, lo que elige, la respuesta en voz y lo que tarda cada paso. Aquí aún no hay foto, así que si Unlost elige una funcionalidad, la pide."""

COMO_LLEGAMOS_ENTREGA = """### Alternativas evaluadas

El clasificador cambió cada vez que cambiaron las funcionalidades. En cada vuelta lo probamos con las frases de los criterios y con cinco audios a ciegas, grabados sin mirar la pregunta. Cada cambio sale de un fallo de la vuelta anterior.

| Fecha | Qué probamos | Criterios | A ciegas | Qué aprendimos |
|---|---|---|---|---|
| 03/12 | Tres opciones, con el umbral de 0,5 subido a 0,7 | 8 de 9 | 4 de 5 | Con 0,5, una charla de fútbol salía carta. Con 0,7 pasa a duda, y preguntar es el fallo seguro |
| 06/12 | Cuatro funcionalidades, sumando la probabilidad de cada token de la opción | 6 de 9 | 1 de 5 | Tiraba hacia la carta. Pensamos que castigaba a las opciones con más tokens |
| 06/12 | Solo el primer token | 7 de 9 | 2 de 5 | La hipótesis era falsa: las seguridades salieron casi iguales (0,604 frente a 0,608). Nos quedamos con esta por ser una sola pasada del modelo |
| 06/12 | Frases resueltas en la pregunta (*few-shot*) | 8 de 9 | 3 de 5 | Marcan las fronteras que fallaban, como «¿dónde puedo cenar?» (ninguna) frente a «¿cuál no lleva lactosa?» (carta) |
| 12/12 | Sin la cinta, tres funcionalidades | 7 de 10 | 1 de 5 | Las frases de maletas se van al control con mucha seguridad. No retocamos la pregunta para aprobar |

Antes del 12/12 había otras funcionalidades, así que se comparan las vueltas, no las cifras. La última fila es la de este cuaderno: 7 de 10 y 1 de 5 son los 8 de 15 de la matriz de abajo.

Descartamos sin llegar a Colab:
- **Pedirle al LLM un JSON con su seguridad.** Se la inventa y no siempre da un JSON válido.
- **Un clasificador *zero-shot* con NLI.** Sería otro modelo en la T4 para lo mismo.
- **Palabras clave.** No entienden otras formas de pedirlo ni las erratas de Whisper.

Todas las pruebas de esta parte, ejecutadas: {evidencia}"""

METRICAS_ENTREGA = """**Whisper** no falla ninguna palabra (WER 0 %). Todos los errores son de entender, no de oír.

**Clasificador.** Cuando elige carta, donde o ninguna, acierta siempre (precision 1,0). Lo débil es «ninguna»: de 6 audios que piden algo que Unlost no hace, 1 acierta, 2 preguntan y 3 se van al control. Los tres hablan de maletas («¿Ya sale mi maleta?», «Mira mi maleta» y «Do I have everything in my suitcase?»). Al quitar la cinta, el modelo de 1,5B junta maleta con control, y con tanta seguridad (de 0,77 a 0,99) que el umbral no lo frena. No añadimos frases de maletas a la pregunta: sería ajustar el modelo a lo que evaluamos. Y el fallo no hace daño, porque sin foto el control solo pide mirar la bandeja.

**Latencia.** Con los modelos cargados, oír tarda menos de 1 s y entender 0,4 s. Lo que más pesa es hablar, porque gTTS va por internet. La primera petición tarda más (29 s en oír y 68 s en entender), porque descarga y carga Whisper y Qwen.

### Límites

- **Se equivoca con seguridad.** Un LLM de 1,5B puede fallar muy seguro, como con las maletas, y el umbral no lo frena. Queda en `registro.jsonl` con su seguridad.
- **Duda con frases muy cortas.** «Where am I?» dio donde con 0,63, y Unlost preguntó en vez de actuar.
- **No probamos un clasificador mayor.** En la carta, pasar de 1,5B a 3B y 7B no arregló nada (sección 7). Y la T4 tiene que dejar sitio a Qwen3-VL y a SD 3.5."""


def medir(raiz: Path) -> str:
    """La llamada a medir_base con los diez audios que no tienen tarjeta en la entrega."""
    filas = [(e["audio"], e["perfil"], e["esperado"], e["frase"]) for e in ejemplos(raiz) if e["audio"] not in PRINCIPALES]
    filas += [((LIBRES.parent / CARPETA / l["audio"]).as_posix(), l["perfil"], l["esperado"], None) for l in libres(raiz)]
    return "medir_base([\n" + "".join(f"    {fila!r},\n" for fila in filas) + "])"


def entrega(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(INTRO_ENTREGA, id=ANCLA)]
    por_audio = {e["audio"]: e for e in ejemplos(raiz)}
    for audio in PRINCIPALES:
        ejemplo = por_audio[audio]
        celdas.append(celda_codigo(llamada_ver_ejemplo(audio, ejemplo["perfil"], ejemplo["esperado"], frase=ejemplo["frase"]),
                                   titulo=f"{NOMBRES[ejemplo['perfil']]}: «{ejemplo['frase']}»"))
    celdas.append(celda_codigo(medir(raiz), titulo="Los otros diez audios (criterios y a ciegas), en una tabla"))
    celdas.append(celda_markdown(COMO_LLEGAMOS_ENTREGA.format(evidencia=enlace_evidencia(CARPETA))))
    celdas.append(celda_markdown("### Métricas"))
    celdas.append(celda_codigo(f"metricas_base({CARPETA!r})", titulo="WER, matriz de confusión y precision/recall"))
    celdas.append(celda_markdown(METRICAS_ENTREGA))
    return celdas
