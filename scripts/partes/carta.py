"""La carta sin sustos: Qwen3-VL lee la foto y el código decide los colores."""

import json
from pathlib import Path

from partes.comun import NOMBRES, celda_codigo, celda_markdown, enlace, llamada_ver_ejemplo, nombre_en_ejemplos

TITULO = "La carta sin sustos"
ANCLA = "carta"
ANEXO = "B"
PAQUETES = ["diffusers"]
GPU = True
HF_TOKEN = True  # SD 3.5 Medium lo pide para dibujar el plato

# Sus audios y fotos, en la carpeta de su cuaderno. El JSON se queda en ejemplos/.
CARPETA = "2-carta"
CARTA = Path("ejemplos") / "carta.json"

# La carta real de la parte principal. Las demás van al anexo.
REAL_PRINCIPAL = ("Da Enzo", "lucia")

COMO_FUNCIONA = (
    "Lucía o Tom miran una carta y preguntan qué pueden pedir. Qwen3-VL-4B mira la foto entera y copia en "
    "JSON cada plato con su precio, sus números de alérgeno y su descripción. El código decide. Traduce "
    "cada número con la tabla fija del Reglamento (UE) 1169/2011 y pinta cada plato. Verde, se puede pedir. "
    "Amarillo, se puede pero se pasa del presupuesto. Rojo, lleva algo que no se puede. Gris, la carta no "
    "lo dice. Toda respuesta acaba pidiendo que se confirme con el camarero.\n\n"
    "`carta_preparada.png` es una carta de prueba hecha por nosotros para que salgan los cuatro colores. "
    "Con la misma carta, a cada uno le tiene que salir esto."
)

CONTRASTE = (
    "A cada uno le sale un color distinto porque los colores dependen de quién mira. Los Bucatini "
    "all'amatriciana llevan gluten y guanciale, así que para Lucía, celíaca y vegetariana, son rojos. Para "
    "Tom, que solo tiene que evitar los frutos secos, son verdes."
)

REAL = (
    "### Con una carta real de Roma\n\n"
    "Aquí no hay colores esperados. Da Enzo es una foto hecha en la mesa, como la verían las gafas, y su carta "
    "no pone números de alérgeno. Lo que la carta no aclara sale gris, y Unlost da la pregunta para el "
    "camarero en lugar de inventar la respuesta."
)

PROBLEMAS = (
    "#### Problemas y cómo los resolvimos\n\n"
    "1. **Un LLM de 1,5B no entendía las frases de alérgenos.** Encontraba «contiene glutine» pero no sabía "
    "qué significaba. Con modelos mayores apenas mejoró (Qwen2.5-3B acertó 3 de 7 platos con Lucía y 0 con Tom).\n"
    "2. **El OCR no servía con cartas reales.** Una tabla de frases sobre EasyOCR acertaba los 7 platos de la "
    "carta preparada, pero con las de Roma se mezclaban las columnas y los precios.\n"
    "3. **Un modelo que ve la página entera.** Desde el 09/12 la lee Qwen3-VL-4B y el código decide con el "
    "reglamento. Se carga solo para la carta y se suelta al acabar, para que todo quepa en la T4.\n\n"
    "**Límites.** Un plato sin su número sale gris, y un número que el modelo no lee no se puede detectar. "
    "Por eso Unlost pide siempre confirmarlo con el camarero.\n\n"
    "**Límite. La pregunta del plato dura hasta que el viajero pide otra cosa.** Después, decir un número ya "
    "no dibuja nada y hay que volver a enseñarle la carta. Mientras dura, cualquier número que diga se toma "
    "como un plato."
)

LINEA_DE_TIEMPO = """### Cómo llegamos a Qwen3-VL

| Cuándo | Qué probamos | Qué pasó | Qué vino después |
|---|---|---|---|
| 07/12 | Qwen2.5-1.5B, el LLM de la base, sobre lo que leía EasyOCR | Encontraba la frase de alérgeno pero no sabía qué significaba. 1 de 7 platos bien con Lucía y 0 con Tom | Probar modelos mayores |
| 07/12 | Qwen2.5-3B y Qwen2.5-7B en 4 bits | 3 y 2 de 7 con Lucía y 0 con Tom, y el de 7B tardaba 406 s en cargar | Que el código lea las frases con una tabla |
| 07/12 y 08/12 | Una tabla de frases en seis idiomas sobre EasyOCR | Los 7 platos bien con la carta preparada, pero en las cartas reales se mezclaban las columnas y salían precios falsos | Un modelo que vea la página entera |
| 09/12 | Qwen3-VL-4B copia la carta en JSON y el código decide con el reglamento | Rione 13 con sus 56 platos y todos los precios, y los alérgenos bien en 36 de 49 | Lo que hay ahora |
| 12/12 | SD 3.5 Medium dibuja el plato verde que pide el viajero | Una imagen orientativa, que nunca cambia un color | |

Debajo va cada paso con sus pruebas."""

PLATO = (
    "Cada plato verde sale con su número en la voz y en la foto, y Unlost pregunta si quiere ver cómo es "
    "alguno. Si en la petición siguiente dice un número, SD 3.5 Medium dibuja ese plato con su nombre y su "
    "descripción de la carta. Es una imagen orientativa: lo pone la imagen, lo dice la voz y nunca cambia "
    "ningún color. Cada ejemplo va justo después de su carta, porque contesta a la pregunta de esa carta.\n\n"
    "SD 3.5 Medium pide aceptar su licencia en Hugging Face y tener el secreto `HF_TOKEN` en Colab, con el "
    "acceso dado a este cuaderno antes de ejecutar (si se da a mitad, el primer plato sale sin dibujar). Va sin "
    "el codificador T5, porque con él se acaba la RAM del Colab gratuito, y tarda un minuto en cargar y unos "
    "15 s en dibujar."
)

EMOJI = {"verde": "🟢", "amarillo": "🟡", "rojo": "🔴", "gris": "⚪"}

INTENTO_QWEN = """#### Primero lo intentamos con Qwen 1.5B

Esto es historia. La carta preparada de entonces decía los alérgenos con frases («senza glutine», «contiene glutine») y no con números. Antes de la tabla de frases, la carta la leía Qwen2.5-1.5B-Instruct, el LLM de la base, y el código solo aceptaba lo que citara tal cual. El 07/12 pasamos la carta preparada con lo que leyó EasyOCR de verdad, sin muestreo, de tres formas. Las tres fallaron.

**1. Toda la carta de golpe** (la extracción de `f1-carta`). De 7 platos devolvió 3, y para el carciofi citó «contiene frutta a guscio» como motivo de que no es vegetariano. La cita estaba en la carta, en la nota del pie, así que pasaba la comprobación. A Lucía solo le salió bien el cacio e pepe, y a Tom todo gris.

```
{"idioma": "it", "platos": [
  {"gluten": {"dice": "no apto", "cita": "contiene glutine"}, "vegetariana": {"dice": "no apto", "cita": "contiene frutta a guscio"}},
  {"gluten": {"dice": "apto", "cita": "senza glutine"}, "vegetariana": {"dice": "apto", "cita": "vegetariano"}},
  {"gluten": {"dice": "no apto", "cita": "contiene glutine"}, "vegetariana": {"dice": "no apto", "cita": "non è vegetale"}}]}
```

**2. Plato a plato**, con las notas de la carta. Encontró la frase buena, pero le puso «no dice».

| Plato | Gluten | Vegetariana |
|---|---|---|
| 1. Carciofi | «no dice», cita «Senza glutine» | «no dice», cita «vegetariano» |
| 4. Amatriciana | «contiene glutine» (no es una respuesta válida), cita «Trattoria Unlost» | «no dice», cita «Nessun piatto contiene frutta a guscio» |
| 6. Abbacchio | «no dice», cita «Senza glutine» | «no dice», cita «Carne d'agnello» |

**3. Puntuando sí, no o nada**, como el clasificador, sin generar texto. Salió casi al azar.

| Plato y pregunta | Respuesta de Qwen |
|---|---|
| Carciofi («senza glutine»), ¿lleva gluten? | sí, 0,68 |
| Amatriciana («contiene glutine»), ¿lleva gluten? | no, 0,80 |
| Tiramisù («frutta a guscio»), ¿lleva frutos secos? | no, 0,97 |

**Lo que aprendimos.** Un modelo de 1,5B encuentra la frase, pero no sabe qué significa. Las frases que importan para la salud son pocas y fijas en cada idioma, así que las lee el código con una tabla, como la leyenda de los números. Qwen solo completa lo que la tabla no aclara, y su cita tiene que estar en la carta y nombrar la restricción."""

LECTURA_CON_QWEN_VL = """#### Ahora, con Qwen3-VL

Después vino una tabla de frases en seis idiomas, leída por el código sobre lo que daba EasyOCR. Con la carta preparada acertaba los 7 platos, pero con las cartas reales no. Las columnas se mezclaban, el precio que va una vez por sección no llegaba a cada plato, las leyendas de 8 píxeles no se leían y el OCR pegaba a un plato palabras de otro. Por eso desde el 09/12 la carta la lee Qwen3-VL-4B-Instruct.

1. **El modelo copia.** Mira la foto entera y devuelve un JSON. Por cada plato da el nombre, el precio, los alérgenos tal como están escritos, la descripción, si es vegetariano con el ingrediente que lo decide, y su caja en la foto.
2. **El código decide.** Traduce cada número de alérgeno con la tabla fija del Reglamento (UE) 1169/2011, sin mirar la leyenda de la foto, e ignora lo que no sea un número del 1 al 14. Un plato sin números sale gris. Un «no vegetariano» solo cuenta si el ingrediente está escrito en el plato. Después pinta con las mismas reglas de siempre.
3. **Siempre con el camarero.** Toda respuesta termina pidiendo que se confirme con el camarero.

Se carga en float16 (la T4 no tiene bfloat16) solo al pedir la carta y se libera al acabar. La carta preparada se rehízo el 09/12 con la lista de números de cada plato y la leyenda al pie. Debajo de cada ejemplo se compara plato a plato el color que sale con el esperado."""

LIMITES_CARTA = (
    "**Lo que salió en Colab (T4), 09/12.** Sin errores, y cabe en la T4 junto con la carta, dónde estoy y "
    "el control. Qwen3-VL-4B tardó 108 s en cargar la primera vez y unos 31 s las demás. Leer la carta "
    "preparada llevó 46-47 s, Rione 13 6 min 34 s y 6 min 32 s, Da Enzo 1 min 49 s, Voglia di Pizza 2 min, "
    "Mama Eat 1 min 18 s y el cartel del metro 3 s, que pide otra foto. Rione 13 se cortó en los 6.000 "
    "tokens las dos veces y Unlost se quedó con los 55 platos que llegaron enteros.\n\n"
    "**Límite conocido. Un plato sin su número sale gris.** La carta preparada dio 6 de 7 con Lucía y con "
    "Tom. Los Carciofi alla giudia salen grises en vez de verdes porque Qwen3-VL no leyó su «(9)», y sin "
    "números la carta «no dice» si lleva gluten. Lo damos por bueno, porque el fallo va hacia el gris y no "
    "hacia el verde.\n\n"
    "**Límite conocido. Un número que falta no se ve.** En la prueba en local del 09/12 con Rione 13, Qwen3-VL "
    "sacó los 56 platos con todos sus precios, y los alérgenos bien en 36 de 49. A La gialla le faltó el 8 "
    "y a Napoli el 14. Un plato al que le falta el número de una alergia sale como que no la lleva, así que "
    "a Tom La gialla le saldría verde. Unlost no lo puede detectar, y por eso pide siempre confirmarlo con el "
    "camarero. También leyó «4pz» (el número de piezas) como alérgeno, y eso sí lo arregla el código, que lo "
    "ignora y lo apunta en el registro.\n\n"
    "**Límite conocido. El «sí» vegetariano no se comprueba.** Cuando el modelo dice que un plato no es "
    "vegetariano, el ingrediente tiene que estar escrito en el plato. Cuando dice que sí lo es, no hay nada "
    "en el texto con qué comprobarlo. Es el error peligroso, porque Lucía comería carne, y es el otro motivo "
    "del aviso del camarero.\n\n"
    "**Límite conocido. El orden del reglamento.** Los números se traducen siempre con la tabla del "
    "reglamento. Una carta que use otro orden saldría mal."
)

RESULTADO_COMPARACION = """**Resultado en Colab (T4), 07/12.**

| Modelo | Lucía, aciertos de 7 | Tom, aciertos de 7 | Carga (s) |
|---|---|---|---|
| Qwen2.5-1.5B | 1 | 0 | 7 |
| Qwen2.5-3B | 3 | 0 | 108 |
| Qwen2.5-7B en 4 bits | 2 | 0 | 406 |

**Por qué Tom saca 0.** Lo único que dice que los platos del 1 al 6 no llevan frutos secos es la nota del pie, «Nessun piatto contiene frutta a guscio, tranne il n. 7», y en esa ejecución no se le pasaba a Qwen. Ahora se le pasa, pero en la CPU Qwen 1.5B sigue dando 0 de 7. Responde con los nombres de los platos como claves («carciofi», «tonnarelli») en vez de «frutos secos», y todo se queda en «no dice». Al volver a ejecutar la comparación, los números de Tom con 3B y 7B pueden cambiar.

**Conclusión.** Un modelo mayor no arregla la lectura. El de 7B tarda casi 60 veces más en cargar que el de 1,5B y acierta menos que el de 3B. Eso justificó la tabla de frases, que con la misma carta acertaba los 7 platos con los dos, y después, con las cartas reales, el cambio a Qwen3-VL (09/12)."""

COMPARACION_EN_LA_ENTREGA = (
    "#### Comparación de modelos\n\n"
    "Esto también es historia, con la carta preparada de entonces. La misma carta, solo con el LLM y sin la tabla de frases, con Qwen2.5-1.5B (el de la base), "
    "Qwen2.5-3B y Qwen2.5-7B en 4 bits. Es solo una comparación, y su código está en "
    "`cuadernos/comparar_modelos.ipynb`, que no se entrega.\n\n" + RESULTADO_COMPARACION
)


def carta(raiz: Path) -> dict:
    return json.loads((raiz / CARTA).read_text(encoding="utf-8"))


def archivos(raiz: Path) -> list[str]:
    c = carta(raiz)
    usados = c["como_funciona"] + c["cartas_reales"] + [c["cartel"]]
    nombres = [nombre_en_ejemplos(e[campo]) for e in usados for campo in ("audio", "imagen")]
    for ejemplo in c["plato"]:
        nombres.append(nombre_en_ejemplos(ejemplo["audio"]))
    return nombres


def tabla_de_colores(ejemplos: list[dict]) -> str:
    """La tabla de lo que tiene que salir con la carta preparada, un plato por fila."""
    quienes = [NOMBRES[e["perfil"]] for e in ejemplos]
    filas = ["| Plato | " + " | ".join(quienes) + " |", "|---|" + "---|" * len(quienes)]
    for i, (nombre, _) in enumerate(ejemplos[0]["esperado"]):
        colores = [EMOJI[e["esperado"][i][1]] + " " + e["esperado"][i][1] for e in ejemplos]
        filas.append(f"| {i + 1}. {nombre} | " + " | ".join(colores) + " |")
    return "\n".join(filas)


def es_principal(real: dict) -> bool:
    return (real["restaurante"], real["perfil"]) == REAL_PRINCIPAL


def celdas_de_la_real(real: dict, linea: str = "") -> list[dict]:
    return [
        celda_markdown(f"#### {real['restaurante']} · {NOMBRES[real['perfil']]}" + (f"\n\n{linea}" if linea else "")),
        celda_codigo(llamada_ver_ejemplo(real["audio"], real["perfil"], "carta", real["imagen"], sitio=real["restaurante"])),
    ]


def celdas_del_plato(c: dict, perfil: str) -> list[dict]:
    """El ejemplo de ver un plato de quien acaba de leer la carta preparada."""
    celdas = []
    for ejemplo in c["plato"]:
        if ejemplo["perfil"] == perfil:
            celdas.append(celda_markdown(
                f"#### Y después {NOMBRES[perfil]} dice «{ejemplo['frase']}»\n\n" + PLATO))
            celdas.append(celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], perfil, "carta")))
    return celdas


def principal(raiz: Path) -> list[dict]:
    c = carta(raiz)
    celdas = [celda_markdown(
        f"## {TITULO}\n\n" + COMO_FUNCIONA + "\n\n" + tabla_de_colores(c["como_funciona"]) + "\n\n" + CONTRASTE, id=ANCLA)]
    for ejemplo in c["como_funciona"]:
        celdas.append(celda_markdown(f"#### {NOMBRES[ejemplo['perfil']]} dice «{ejemplo['frase']}»"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(
            ejemplo["audio"], ejemplo["perfil"], "carta", ejemplo["imagen"], ejemplo["esperado"])))
        celdas += celdas_del_plato(c, ejemplo["perfil"])
    celdas.append(celda_markdown(REAL))
    for real in c["cartas_reales"]:
        if es_principal(real):
            celdas += celdas_de_la_real(real)
    celdas.append(celda_markdown(
        PROBLEMAS + "\n\n" + enlace(f"→ Anexo {ANEXO}. La carta a fondo", f"anexo-{ANEXO.lower()}") + ", con los "
        "modelos que probamos, las demás cartas reales, los tiempos y un cartel que no es una carta"))
    return celdas


def a_fondo(raiz: Path) -> list[dict]:
    c = carta(raiz)
    celdas = [
        celda_markdown(
            f"## Anexo {ANEXO}. La carta a fondo\n\n" + enlace("↩ volver a la carta", ANCLA) + "\n\n" + LINEA_DE_TIEMPO,
            id=f"anexo-{ANEXO.lower()}"),
        celda_markdown(INTENTO_QWEN),
        celda_markdown(COMPARACION_EN_LA_ENTREGA),
        celda_markdown(LECTURA_CON_QWEN_VL),
        celda_markdown(
            "### Las demás cartas reales\n\n"
            "Fotos de cartas de verdad, hechas en Roma, con la pregunta de Lucía, y Rione 13 también con la de "
            "Tom, que tiene alergia a los frutos secos y lee la carta en inglés.\n\n" + LIMITES_CARTA),
    ]
    for real in c["cartas_reales"]:
        if not es_principal(real):
            celdas += celdas_de_la_real(real)
    cartel = c["cartel"]
    celdas.append(celda_markdown(
        f"### Criterio {cartel['criterio']} · Un cartel del metro\n\n"
        f"{NOMBRES[cartel['perfil']]} dice «{cartel['frase']}» mirando un cartel del metro de Roma. "
        "No es una carta, así que Unlost lo tiene que decir y pedir otra foto, sin inventarse platos."))
    celdas.append(celda_codigo(llamada_ver_ejemplo(cartel["audio"], cartel["perfil"], "carta", cartel["imagen"])))
    return celdas


# El cuaderno de entrega

ENTREGA = Path("docs") / "entrega"

MODELOS = (
    "| Modelo | Qué entra | Qué sale | Por qué este |\n"
    "|---|---|---|---|\n"
    "| Qwen3-VL-4B-Instruct | La foto entera de la carta | Un JSON con cada plato: nombre, precio, números de "
    "alérgeno, descripción, si es vegetariano y su caja en la foto | Ve la página entera, así que no mezcla columnas "
    "como el OCR. Solo copia, no decide nada. Ocupa unos 9 GB, así que se carga para cada carta y se suelta al acabar |\n"
    "| SD 3.5 Medium | El nombre y la descripción del plato verde que pide el viajero | Una imagen del plato, con la "
    "franja de imagen orientativa | Es IA generativa, como la de la Unidad 7. En nuestra comparación fue el único que "
    "reconoció los 7 platos sin pintar nada que la carta no dice |\n"
    "| Qwen2.5-1.5B-Instruct | Los nombres de los platos verdes y la cocina del idioma de la carta | Cuáles son "
    "típicos de esa cocina | El mismo LLM de la base. Es la única línea de la respuesta que viene de un modelo |\n\n"
    "La foto marcada es la realidad aumentada de la Unidad 7: Unlost pinta encima de la carta lo que el viajero no "
    "puede leer. Los precios se pasan a la moneda del perfil con el cambio del día del Banco Central Europeo, y sin "
    "internet con una tabla fija."
)

INTRO_ENTREGA = (
    "## La carta sin sustos\n\n" + COMO_FUNCIONA + "\n\n{colores}\n\n" + CONTRASTE + "\n\n" + MODELOS
)

COMO_LLEGAMOS = """### Cómo llegamos aquí

| Cuándo | Qué probamos | Qué pasó | Qué decidimos |
|---|---|---|---|
| 07/12 | Qwen2.5-1.5B, el LLM de la base, sobre el texto de EasyOCR | Encontraba la frase de alérgeno pero no sabía qué significaba. 1 de 7 platos bien con Lucía y 0 con Tom | Probar modelos mayores |
| 07/12 | Qwen2.5-3B y Qwen2.5-7B en 4 bits | 3 y 2 de 7 con Lucía y 0 con Tom. El de 7B tardaba 406 s en cargar | Un modelo mayor no arregla la lectura. Las frases las lee el código con una tabla |
| 07/12 y 08/12 | Una tabla de frases en seis idiomas sobre EasyOCR | Los 7 platos bien con la carta preparada. Con las cartas reales se mezclaban las columnas y salían precios falsos | Un modelo que vea la página entera |
| 09/12 | Qwen3-VL-4B copia la carta en JSON y el código decide con el reglamento | Rione 13 con sus 56 platos y todos los precios, y los alérgenos bien en 36 de 49 | Lo que hay ahora |
| 12/12 | SD-Turbo, SDXL-Turbo y SD 3.5 Medium dibujan los 7 platos | Solo SD 3.5 acierta los 7 | Dibuja el plato que pide el viajero |

**Con EasyOCR, la carta preparada salía bien (07/12)**, con los 7 platos y sus colores para Lucía:

![La carta preparada con EasyOCR y la tabla de frases](attachment:0712_preparada_ocr.jpg)

**Pero con una carta de verdad no (07/12).** En Rione 13 el OCR mezclaba las columnas, sacaba precios que no existen (1,70 o 6,71) y casi todo salía gris, con la pregunta para el camarero encima:

![Rione 13 con EasyOCR](attachment:0712_rione13_ocr.jpg)

**Con Qwen3-VL, la misma carta (09/12).** Cada plato en su caja con su precio. A Lucía, que es celíaca, casi todo le sale rojo:

![Rione 13 con Qwen3-VL](attachment:0912_rione13_qwen_vl.jpg)

**Qué modelo dibuja el plato (12/12).** Los tres con los 7 platos de la carta preparada, tal como los leyó Qwen3-VL. SD-Turbo puso algo como marisco en el risotto vegetariano y SDXL-Turbo no reconoció los carciofi alla giudia y puso setas en el risotto. SD 3.5 Medium es más lento, pero solo se dibuja el plato que se pide. Va sin el codificador T5, porque con él se acababa la RAM de Colab.

| Modelo | Carga | Por imagen | Memoria de la GPU |
|---|---|---|---|
| SD-Turbo | 18 s | 0,5-1,3 s (3,9 la primera) | 3,2 GB |
| SDXL-Turbo | 35 s | 0,4-0,5 s | 7,7 GB |
| SD 3.5 Medium | 59 s | 14-17 s | 7,4 GB |

![Los 7 platos con los tres modelos](attachment:cuadricula.jpg)"""

CAPTURAS = ["0712_preparada_ocr.jpg", "0712_rione13_ocr.jpg", "0912_rione13_qwen_vl.jpg", "cuadricula.jpg"]

EJEMPLOS_ENTREGA = (
    "### Los ejemplos\n\n"
    "Primero la carta preparada, con los colores que tienen que salir. Después cuatro cartas reales de Roma, "
    "hechas en la mesa como las verían las gafas, y un cartel que no es una carta. Debajo de cada carta sale la "
    "foto marcada y, en la preparada, la comparación plato a plato con lo esperado.\n\n"
    "Para dibujar el plato, SD 3.5 Medium pide aceptar su licencia en Hugging Face y tener el secreto `HF_TOKEN` en "
    "Colab con acceso a este cuaderno, dado antes de ejecutar."
)

# Lo que nos encontramos con cada ejemplo, debajo de su título.
LINEA_PREPARADA = {
    "lucia": "En Colab salió 6 de 7. Los Carciofi alla giudia salen grises en vez de verdes, porque Qwen3-VL no lee su "
             "«(9)». El fallo va hacia el gris, nunca hacia el verde.",
    "tom": "La misma carta da otros colores. Los Bucatini son verdes para Tom y rojos para Lucía. También 6 de 7, por los "
           "mismos Carciofi.",
}
LINEA_PLATO = {
    "lucia": "Unlost recuerda los verdes de la carta anterior y dibuja el primero, los Tonnarelli cacio e pepe. Tarda unos "
             "3 minutos porque carga SD 3.5 por primera vez.",
    "tom": "Dibuja los Bucatini all'amatriciana, el segundo verde de Tom. Con SD 3.5 ya cargado, menos de un minuto.",
}
LINEA_REAL = {
    "Da Enzo": "Su carta no pone números de alérgeno, así que todo sale gris y Unlost da una pregunta para el camarero "
               "por plato. En la foto solo va «?», porque con la pregunta entera los rótulos se amontonaban.",
    "Voglia di Pizza": "Esta carta sí trae la leyenda de alérgenos. Con el OCR, la parmigiana salía no vegetariana por "
                       "un «Pollo» de otra línea. Ahora un «no vegetariano» solo cuenta si el ingrediente está en el plato.",
    "Mama Eat": "Otra carta real de Roma. En Colab se leyó en 1 min 18 s.",
    "Rione 13": "La carta más grande, con 56 platos. Qwen3-VL se corta en los 6.000 tokens y Unlost se queda con los "
                "platos que llegan enteros. La voz leía 44 platos (11 s de audio), así que ahora dice 3 y cuántos más "
                "hay en verde en la foto.",
}
LINEA_CARTEL = ("No es una carta, así que Unlost lo dice y pide otra foto, sin inventarse platos. Qwen3-VL "
                "tarda 3 s en verlo.")

MEDIDAS_ENTREGA = (
    "### Las medidas\n\n"
    "Con las cartas de arriba ya ejecutadas. Cuántos colores salen como se esperaban en la carta preparada y, en "
    "cada carta, cuántos platos lee, de qué color y cuánto tarda Qwen3-VL en leerla (sin contar la carga)."
)

LIMITES_ENTREGA = (
    "### Límites\n\n" + LIMITES_CARTA.split("\n\n", 1)[1] + "\n\n"
    "**Límite. La pregunta del plato dura hasta que el viajero pide otra cosa.** Después, decir un número ya no "
    "dibuja nada y hay que volver a enseñarle la carta."
)


def entrega(raiz: Path) -> list[dict]:
    c = carta(raiz)
    celdas = [celda_markdown(INTRO_ENTREGA.replace("{colores}", tabla_de_colores(c["como_funciona"])), id=ANCLA),
              celda_markdown(COMO_LLEGAMOS, adjuntos=[raiz / ENTREGA / nombre for nombre in CAPTURAS]),
              celda_markdown(EJEMPLOS_ENTREGA)]
    for ejemplo in c["como_funciona"]:
        perfil = ejemplo["perfil"]
        celdas.append(celda_markdown(
            f"#### Carta preparada · {NOMBRES[perfil]} dice «{ejemplo['frase']}»\n\n{LINEA_PREPARADA[perfil]}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], perfil, "carta", ejemplo["imagen"],
                                                       ejemplo["esperado"], sitio="Carta preparada")))
        for plato in c["plato"]:
            if plato["perfil"] == perfil:
                celdas.append(celda_markdown(f"#### Y después {NOMBRES[perfil]} dice «{plato['frase']}»\n\n{LINEA_PLATO[perfil]}"))
                celdas.append(celda_codigo(llamada_ver_ejemplo(plato["audio"], perfil, "carta")))
    # Rione 13 sale una vez, con Tom: con Lucía repite carta y tarda 7 minutos más.
    reales = [r for r in c["cartas_reales"] if not (r["restaurante"] == "Rione 13" and r["perfil"] == "lucia")]
    reales.sort(key=lambda r: r["restaurante"] == "Rione 13")
    for real in reales:
        celdas += celdas_de_la_real(real, LINEA_REAL[real["restaurante"]])
    cartel = c["cartel"]
    celdas.append(celda_markdown(f"#### Un cartel del metro · {NOMBRES[cartel['perfil']]} dice «{cartel['frase']}»\n\n{LINEA_CARTEL}"))
    celdas.append(celda_codigo(llamada_ver_ejemplo(cartel["audio"], cartel["perfil"], "carta", cartel["imagen"],
                                                   sitio="Cartel del metro")))
    celdas += [celda_markdown(MEDIDAS_ENTREGA), celda_codigo(f"ver_colores({CARPETA!r})"), celda_markdown(LIMITES_ENTREGA)]
    return celdas
