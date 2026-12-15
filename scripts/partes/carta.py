"""La carta sin sustos: Qwen3-VL lee la foto y el código decide los colores."""

import json
from pathlib import Path

from partes.comun import (NOMBRES, celda_codigo, celda_markdown, enlace, enlace_evidencia, imagen,
                          llamada_ver_ejemplo, nombre_en_ejemplos)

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


# El cuaderno de entrega, con el formato del de la asignatura

ENTREGA = Path("docs") / "entrega"
CAPTURA = ENTREGA / "0712_rione13_ocr.jpg"

INTRO_ENTREGA = (
    "## 7. Lectura de la carta (Qwen3-VL)\n"
    "\n"
    "Qwen3-VL-4B transcribe cada plato de la foto a JSON: nombre, precio y alérgenos. Después, el código "
    "le asigna un color según el Reglamento (UE) 1169/2011 y el perfil: 🟢 se puede pedir, 🟡 supera el "
    "presupuesto, 🔴 no se puede pedir y ⚪ la carta no da información suficiente. Por ejemplo, los "
    "Bucatini salen en rojo para Lucía y en verde para Tom."
)

PLATO_ENTREGA = (
    "### 7.1 Imagen del plato (SD 3.5 Medium)\n"
    "\n"
    "Después de leer la carta, si el viajero dice el número de un plato verde, SD 3.5 lo dibuja. La "
    "imagen es solo orientativa y no cambia ningún color. Necesita el secreto `HF_TOKEN`. En «El 1», la "
    "opción más alta es control, pero con 0,49 no llega al umbral de 0,7; como hay un plato pendiente y "
    "se oye un número, Unlost lo dibuja."
)

REALES_ENTREGA = (
    "### 7.2 Cartas reales de Roma\n"
    "\n"
    "Da Enzo no indica alérgenos, así que todo sale en gris con la pregunta para el camarero. Rione 13 es"
    " una carta grande, con 56 platos. El cartel del metro sirve para comprobar que Unlost reconoce "
    "cuando una foto no es una carta."
)

COMO_LLEGAMOS_ENTREGA = (
    "### Alternativas evaluadas\n"
    "\n"
    "{captura}\n"
    "\n"
    "- Con EasyOCR y un LLM de 1,5B se encontraba «contiene glutine», pero el modelo no entendía qué "
    "significaba. Con 3B y 7B, como mucho acertaba 3 de 7 platos.\n"
    "- Con cartas reales, el OCR mezclaba columnas e inventaba precios (arriba, Rione 13). Desde el "
    "09/12, la carta la lee Qwen3-VL, que ve la página entera.\n"
    "- Ejecución completa: {evidencia}"
)

METRICAS_ENTREGA = (
    "Whisper solo falla en «El 1», que transcribe como «El Uno» (WER 6,7 %). Todo lo que sale en verde se"
    " puede pedir (precision 1,0), pero 2 de 5 verdes salen en gris (recall 0,6) porque Qwen3-VL no lee "
    "el «(9)» de los Carciofi. Cuando se equivoca, da un gris, nunca un verde."
)

# Las cartas reales de la entrega. Voglia di Pizza, Mama Eat y Rione 13 con Lucía están en evidencias/.
REALES = [("Da Enzo", "lucia"), ("Rione 13", "tom")]


def frase_de(c: dict, audio: str) -> str | None:
    """La frase dicha en un audio de la carta, para el WER. Las cartas reales usan los audios de la preparada."""
    return next((e["frase"] for e in c["como_funciona"] + c["plato"] + [c["cartel"]] if e["audio"] == audio), None)


def entrega(raiz: Path) -> list[dict]:
    c = carta(raiz)
    celdas = [celda_markdown(INTRO_ENTREGA, id=ANCLA), celda_markdown(PLATO_ENTREGA)]
    for ejemplo in c["como_funciona"]:
        celdas.append(celda_codigo(
            llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "carta", ejemplo["imagen"], ejemplo["esperado"],
                                frase=ejemplo["frase"], sitio="Carta preparada"),
            titulo=f"Carta preparada · {NOMBRES[ejemplo['perfil']]}: «{ejemplo['frase']}»"))
        for plato in c["plato"]:
            if plato["perfil"] == ejemplo["perfil"]:
                celdas.append(celda_codigo(llamada_ver_ejemplo(plato["audio"], plato["perfil"], "carta", frase=plato["frase"]),
                                           titulo=f"{NOMBRES[plato['perfil']]}: «{plato['frase']}»"))
    celdas.append(celda_markdown(REALES_ENTREGA))
    por_carta = {(r["restaurante"], r["perfil"]): r for r in c["cartas_reales"]}
    for clave in REALES:
        real = por_carta[clave]
        celdas.append(celda_codigo(
            llamada_ver_ejemplo(real["audio"], real["perfil"], "carta", real["imagen"],
                                frase=frase_de(c, real["audio"]), sitio=real["restaurante"]),
            titulo=f"{real['restaurante']} · {NOMBRES[real['perfil']]}"))
    cartel = c["cartel"]
    celdas.append(celda_codigo(
        llamada_ver_ejemplo(cartel["audio"], cartel["perfil"], "carta", cartel["imagen"], frase=cartel["frase"],
                            sitio="Cartel del metro"),
        titulo=f"Cartel del metro · {NOMBRES[cartel['perfil']]}"))
    celdas.append(celda_markdown(COMO_LLEGAMOS_ENTREGA.format(
        captura=imagen(raiz / CAPTURA, "Rione 13 leída con EasyOCR"), evidencia=enlace_evidencia(CARPETA))))
    celdas.append(celda_markdown("### Métricas"))
    celdas.append(celda_codigo(f"metricas_carta({CARPETA!r})", titulo="WER, matriz de colores y precision/recall"))
    celdas.append(celda_markdown(METRICAS_ENTREGA))
    return celdas
