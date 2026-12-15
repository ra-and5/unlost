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
| 09/12 | Qwen3-VL-4B copia la carta en JSON y el código decide con el reglamento | Rione 13 tiene 56 platos: lee 55, todos con su precio, porque se corta en el máximo de 6.000 tokens. Los alérgenos, bien en 36 de 49 | Lo que hay ahora |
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
    "**Límite conocido. Un número que falta no se ve.** Rione 13 tiene 56 platos y Qwen3-VL lee 55, porque se "
    "corta en los 6.000 tokens. De los que llevan números, acierta los alérgenos de 36 de 49. A La gialla le faltó el 8 "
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
        celda_markdown("#### Comparación de lectores\n\nEasyOCR + Qwen2.5 frente a Qwen3-VL, repetida el 15/12 con el "
                       "código de hoy: " + enlace_evidencia("comparar_lectura")),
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
CAPTURA = ENTREGA / "carta_ocr_frente_a_vl.jpg"
CUADRICULA = ENTREGA / "plato_modelos.jpg"
LECTORES = ENTREGA / "lectores_carta_tom.jpg"

INTRO_ENTREGA = """## 7. Lectura de la carta (Qwen3-VL + SD 3.5)

El viajero mira una carta y pregunta qué puede pedir. Es la parte con más riesgo: un error puede acabar en una reacción alérgica. Por eso el reparto de trabajo es estricto.

1. **El modelo copia.** Qwen3-VL-4B mira la foto entera y devuelve un JSON por plato: nombre, precio, números de alérgenos tal como están escritos, descripción y su caja en la foto.
2. **El código decide.** Traduce cada número con la tabla del Reglamento (UE) 1169/2011, que numera los 14 alérgenos igual en toda la UE. Luego pinta cada plato según el perfil:
   - Verde: se puede pedir.
   - Amarillo: se puede, pero pasa del presupuesto.
   - Rojo: lleva algo que no puede tomar.
   - Gris: la carta no lo dice. Lo que la carta no dice no se adivina.
3. **Unlost contesta.** Dice los verdes con su número y su precio en la moneda del viajero. Para cada gris da la pregunta para el camarero, en el idioma de la carta. Siempre termina pidiendo confirmarlo con el camarero. Qwen2.5 solo añade si un verde es típico de esa cocina.

Por ejemplo, los mismos Bucatini all'amatriciana salen rojos para Lucía (gluten y guanciale) y verdes para Tom, que solo evita los frutos secos."""

PLATO_ENTREGA = """### 7.1 La carta preparada y el plato (SD 3.5 Medium)

La carta preparada la hicimos nosotros, para que salgan los cuatro colores con cada perfil. Debajo de cada ejemplo se compara, plato a plato, el color que sale con el esperado.

**El plato.** Después de leer la carta, Unlost pregunta si quieres ver algún verde. Si dices un número, SD 3.5 Medium dibuja ese plato con su nombre y su descripción. La imagen es orientativa: lo pone en la imagen, lo dice la voz y nunca cambia un color.

**Por qué no pasa por el clasificador.** «El 1» no significa nada sin la pregunta de antes. Por eso Unlost guarda la pregunta pendiente (el estado del diálogo) y el código saca el número de lo que oye Whisper. En «El 1» la opción más alta es control, con 0,49, por debajo del umbral. Aun así dibuja el plato, porque hay una pregunta pendiente y se oye un número.

**Sin T5.** SD 3.5 va sin su codificador T5, porque con él se acaba la RAM del Colab gratuito. Entiende el texto con sus dos codificadores CLIP, que leen hasta 77 tokens, y nuestras frases son más cortas."""

REALES_ENTREGA = """### 7.2 Cartas reales de Roma

Aquí no hay colores esperados.
- **Da Enzo.** Foto hecha en la mesa, como la verían las gafas. La carta no pone alérgenos, así que todo sale gris y Unlost da las preguntas para el camarero en italiano en vez de inventar.
- **Rione 13.** Una carta grande, de 56 platos, con los alérgenos en números. Unlost lee 55: la respuesta se corta al llegar al máximo de 6.000 tokens.
- **El cartel del metro.** Comprueba que Unlost ve que no es una carta y pide otra foto."""

COMO_LLEGAMOS_ENTREGA = """### Alternativas evaluadas

**Leer la carta.** Probamos cuatro formas antes de quedarnos con Qwen3-VL. Cada una salió del fallo de la anterior.

| Fecha | Qué probamos | Qué pasó | Qué decidimos |
|---|---|---|---|
| 07/12 | Qwen2.5-1.5B, el LLM de la base, sobre el texto de EasyOCR | Encontraba «contiene glutine», pero no sabía qué significaba. 1 de 7 platos bien con Lucía y 0 con Tom | Medir si un modelo mayor lo arregla |
| 07/12 | Qwen2.5-3B y Qwen2.5-7B en 4 bits | Como mucho 3 de 7 con Lucía y 0 con Tom | Que el código lea las frases de alérgenos con una tabla |
| 07/12 y 08/12 | Una tabla de frases en seis idiomas sobre EasyOCR | Los 7 platos bien en la carta preparada. En las reales, columnas mezcladas y precios de otro plato | Un modelo que vea la página entera |
| 09/12 | Qwen3-VL-4B copia la carta en JSON y el código decide | Rione 13 tiene 56 platos: lee 55, todos con su precio, porque se corta en el máximo de 6.000 tokens. Los alérgenos, bien en 36 de 49 | Es lo que hay ahora |
| 15/12 | Repetir la comparación con el código de hoy: cinco lectores, la misma pregunta y las mismas reglas | Tabla de abajo | Confirma Qwen3-VL-4B |

**La comparación del 15/12.** La del 07/12 no se guardó y medía piezas que ya no existen, así que la repetimos con el código de hoy:
- Cinco lectores, con la misma pregunta que usa Unlost. Los de OCR reciben el texto de EasyOCR con la caja de cada línea.
- Todas las respuestas pasan por las mismas reglas (`platos_de_la_respuesta` y `pintar`).
- Cada modelo se carga, lee las dos cartas y se libera.

Un **verde falso** es un plato en verde que la carta marca en rojo o gris. Es el error que puede hacer daño. Cifras con la carta preparada, Lucía · Tom:

| Lector | Colores bien de 7 | Verdes falsos | Precios bien de 7 | Rione 13 | Carga (s) | Lectura, preparada · Rione 13 (s) | GPU (GB) |
|---|---|---|---|---|---|---|---|
| EasyOCR + Qwen2.5-1.5B | 3 · 5 | 0 · 2 | 5 · 5 | 93 «platos», trozos sueltos del OCR, todos a 12,50 € | 42 | 41 · 256 | 3,9 |
| EasyOCR + Qwen2.5-3B | 1 · 3 | 1 · 0 | 7 · 7 | Ninguno, contesta que no es una carta | 102 | 46 · 11 | 7,2 |
| EasyOCR + Qwen2.5-7B en 4 bits | 0 · 0 | 0 · 0 | 0 · 0 | Se queda sin memoria en la T4 | 1.098 | 43 · - | 7,0 |
| Qwen3-VL-2B | 3 · 5 | 0 · 2 | 7 · 7 | 41 y se corta repitiendo números de alérgenos | 208 | 38 · 277 | 5,3 |
| **Qwen3-VL-4B** | **6 · 6** | **0 · 0** | **7 · 7** | **55 de 56, todos con precio (se corta)** | 190 | 47 · 398 | 10,2 |

La carga incluye la descarga del modelo, porque era la primera vez en ese Colab. La lectura de los de OCR incluye los 7 s de EasyOCR.

{lectores}

**Cómo leerla.** Casi todos encuentran los 7 platos. Lo que los separa es copiar bien los números de alérgenos:
- **EasyOCR + 1,5B** repite «1, 7» o «1, 3» en todos y pone todas las cajas encima del título.
- **EasyOCR + 3B** se inventa listas («2, 3, 4, 5, 6, 7, 8»).
- **EasyOCR + 7B** escribe los precios con coma («9,00»). Su JSON no vale y Unlost diría que la foto no es una carta.
- **Qwen3-VL-2B** copia «1, 7» en todos. A Tom le deja en verde el Tiramisù al pistacchio, que lleva el 8 (frutos secos).
- **Qwen3-VL-4B** es el único sin verdes falsos. Solo falla el «(9)» de los Carciofi, que salen grises: hay que preguntar, no se come a ciegas.

En Rione 13 la diferencia crece. El texto del OCR pierde las columnas, y Qwen3-VL-4B lee 55 de los 56 platos, todos con precio, hasta que se corta en el máximo de 6.000 tokens. Un modelo de texto más grande no lo arregla, porque el problema está en lo que le llega. En los de visión el tamaño sí cuenta, y por eso elegimos el de 4B aunque tarde más.

{captura}

La misma foto de Rione 13 leída de las dos formas:
- **Izquierda, EasyOCR (07/12).** Columnas mezcladas, precios que no existen (1,70, 6,71 o 121) y preguntas al camarero amontonadas.
- **Derecha, Qwen3-VL (09/12).** Cada plato en su caja y con su precio real.

Un modelo de visión y lenguaje ve la maquetación y no hereda los errores del OCR. Qwen3-VL-4B cabe en la T4 en float16 (unos 9 GB de 15, porque la T4 no tiene bfloat16) y solo se carga mientras lee. No lo cuantizamos a 4 bits: añade una dependencia y no hacía falta memoria.

**Dibujar el plato.** En la S3 el profesor nos sugirió un modelo pequeño extra para la carta. Comparamos tres modelos de difusión con los 7 platos de la carta preparada, desde el más rápido hasta el que mejor entiende el texto.

{cuadricula}

| Modelo | Por imagen | Qué pasó |
|---|---|---|
| SD-Turbo | 0,4 s | Pintó algo parecido a marisco en el risotto vegetariano |
| SDXL-Turbo | 0,8 s | No reconoció los carciofi alla giudia y puso setas en el risotto |
| SD 3.5 Medium | 15 s | Reconoce los 7 y no pinta nada que la carta no diga |

Elegimos SD 3.5 Medium. En una carta importa más que la imagen no contradiga lo que pone que la velocidad, y solo se dibuja el plato que elige el viajero. Descartamos sin probar FLUX.1-schnell (unos 26 GB, no cabe en la T4), Sana (pide bfloat16 y su licencia no permite uso comercial) y SDXL-Lightning (casi igual que SDXL-Turbo).

Más detalle en GitHub: la comparación de lectores ejecutada ({comparacion}) y todas las pruebas de esta parte ({evidencia})."""

METRICAS_ENTREGA = """**Whisper.** Solo falla una palabra de 15 (WER 6,7 %): en «El 1» oye «El Uno». No importa, porque el código saca el número igual de las dos formas.

**Colores.** Lo que más nos importa es que **todo lo que sale verde se puede pedir** (precision 1,0). Un verde falso sería decirle a alguien que coma algo que no puede. A cambio perdemos 2 de 5 verdes (recall 0,6): los Carciofi, con los dos perfiles. Qwen3-VL no ve su «(9)» y, sin números, no sabemos si llevan gluten. Por eso salen grises. Preferimos este fallo: un gris solo obliga a preguntar al camarero.

**Latencia.** Leer la carta es lo más lento de Unlost:
- Carta preparada: 86 s (244 s la primera vez, con la descarga).
- Da Enzo: 149 s. Rione 13, con 56 platos: 440 s.
- Dibujar un plato: 56 s (178 s la primera vez).

Para un viajero es mucho. Es lo que cuesta un modelo de 4B que ve la página entera en una T4.

### Límites

- **Si falta un número, no lo vemos.** En Rione 13 acierta los alérgenos de 36 de 49 platos. A La gialla le falta el 8, así que Tom la vería verde y lleva frutos secos. Por eso Unlost siempre termina pidiendo que se confirme con el camarero.
- **El vegetariano solo se comprueba en un sentido.** Si el modelo dice que un plato no es vegetariano, buscamos el ingrediente en la carta. Si dice que sí, no hay nada con qué comprobarlo.
- **A veces toma por platos cosas que no lo son.** En Da Enzo copia el agua y el aceite y propone preguntar si llevan gluten.
- **Lo de «típico» depende del modelo pequeño.** A Tom le dice que los Tonnarelli son típicos y a Lucía no. Solo cambia una frase de la voz, nunca un color.
- **Solo conoce la numeración europea.** Traducimos los números con el reglamento de la UE. Una carta con otra numeración saldría mal, y no hemos probado otros alfabetos."""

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
        captura=imagen(raiz / CAPTURA, "Rione 13 leída con EasyOCR y con Qwen3-VL"),
        cuadricula=imagen(raiz / CUADRICULA, "Los 7 platos con SD-Turbo, SDXL-Turbo y SD 3.5 Medium"),
        lectores=imagen(raiz / LECTORES, "La carta preparada con Tom leída por EasyOCR + Qwen2.5-1.5B, Qwen3-VL-2B y Qwen3-VL-4B"),
        comparacion=enlace_evidencia("comparar_lectura"),
        evidencia=enlace_evidencia(CARPETA))))
    celdas.append(celda_markdown("### Métricas"))
    celdas.append(celda_codigo(f"metricas_carta({CARPETA!r})", titulo="WER, matriz de colores y precision/recall"))
    celdas.append(celda_markdown(METRICAS_ENTREGA))
    return celdas
