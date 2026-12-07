# Design

## Context

Ver proposal.md, «Why». La base y el cambio común ya están archivados. `atender(audio, perfil, imagen=None)` recibe la ruta de la foto, el clasificador elige `carta` y hoy solo contesta «Vale, miro la carta.». Las salidas van a `salidas/<nombre del audio>` (`ruta_salida` en `asistente.py`), el registro es una línea JSON por petición y cada modelo va detrás de una función pequeña para probar la lógica sin GPU. El LLM es Qwen2.5-1.5B-Instruct, ya cargado por el clasificador. En la 4.2 se vio que un LLM pequeño puede equivocarse con mucha seguridad (c6, cinta 1,00), y por eso aquí el LLM lee e interpreta, pero el color lo decide el código con lo que el LLM puede citar de la carta.

## Goals / Non-Goals

**Goals:**
- Que cada criterio de la Historia 2 tenga su test con modelos de mentira, sin GPU ni red.
- Que el color de cada plato se pueda explicar en la defensa con una regla y la frase de la carta que la sostiene.
- Que Unlost siga funcionando sin internet, porque el cambio de moneda tiene reserva.

**Non-Goals:**
- Tocar el clasificador, el umbral o el modelo.
- Usar un modelo de visión y lenguaje que devuelva cajas (opción D de la idea §4.1). Es pesado para Colab y da menos control.
- Entender cualquier leyenda de alérgenos (ver Risks).

## Decisions

1. **Cuatro piezas nuevas en `unlost/`.** `cambio.py` convierte precios con el servicio web y su reserva. `lectura_carta.py` pasa de la foto a una lista de platos con su texto, su caja, su precio y lo que la carta dice de cada alérgeno y de la dieta (OCR, agrupación y extracción con el LLM). `carta.py` tiene las reglas del color, la pregunta al camarero, la recomendación y los mensajes en `es` y `en`, todo en código puro. `imagen.py` pinta los recuadros, y la pueden reusar las otras funcionalidades. Se exportan después de `clasificador.py` y antes de `asistente.py` en el orden `cambio`, `carta`, `lectura_carta` e `imagen`, porque el `Plato` vive en `carta.py` y la lectura lo usa. Descartado un solo `carta.py` grande, porque el profesor avisó de los archivos larguísimos y así cada modelo sigue detrás de una función pequeña.
2. **Localizar cada plato con A+E y B de reserva (supuesto 1).** El OCR da cada línea con su caja. Si muchas líneas empiezan por un número de plato (1, 2, 3… o 1., 2.), el código agrupa de un número al siguiente (E). Si no, el LLM recibe las líneas numeradas y devuelve qué líneas forman cada plato (A). Si su respuesta no es válida (no es JSON, deja líneas fuera o las repite), el código agrupa por posición hasta cada precio (B). La caja del plato es la unión de las cajas de sus líneas. Descartados D (modelo de visión y lenguaje con cajas, pesado) y C (Florence-2, que sigue dando líneas y habría que agrupar igual). **Cambiado el 07/12, con el recorte del código.** Se quita A, porque Qwen 1.5B no supo leer la carta preparada y la comparación de modelos dio lo mismo con modelos mayores. Quedan E, por el número del plato, y B, por posición. El registro apunta E o B.
3. **El LLM solo puede afirmar lo que cita (supuesto 4).** Para cada plato, el LLM devuelve, por cada alérgeno del perfil y por la dieta, `sí`, `no` o `no dice`, y la frase de la carta en la que se apoya («senza glutine», «con pancetta»). El código comprueba que esa frase está, tal cual, en el texto del plato o en una nota general de la carta («todos los platos son sin gluten»). Si no está, la respuesta pasa a `no dice`. Así se cumple el criterio 8, porque lo que el modelo sepa por su cuenta no llega al color. Descartadas las tablas de palabras clave por idioma (no generalizan a otras cartas ni a otros idiomas) y fiarse del LLM sin cita (se equivoca con mucha seguridad). **Cambiado el 07/12.** Qwen 1.5B no supo leer la carta preparada de ninguna de las tres formas probadas (cambio `f1-frases-carta`), así que las frases claras pasaron a leerse con una tabla y, con el recorte del código, Qwen dejó de leer la carta. El criterio 8 se cumple igual: lo que la carta no dice sale gris.
4. **El color, con reglas en código y en orden.** Rojo si alguno es `no`. Si no, gris si alguno es `no dice`. Si no, verde o amarillo según el precio convertido frente a `presupuesto_plato`. Cada plato guarda el motivo en una frase («gris: la carta no dice si lleva gluten»). La salud va antes que el precio, como decidió el autor el 07/12.
5. **Cambio con Frankfurter y tabla fija de reserva (supuesto 2).** `GET https://api.frankfurter.dev/v1/latest?base=<moneda de la carta>&symbols=<moneda del perfil>` con `urllib` de la biblioteca estándar y 5 s de espera. Si falla por lo que sea (sin red, error, moneda que no tiene), se usa `CAMBIO_FIJO`, una tabla con base en el euro y su fecha, sacada del mismo servicio. El registro apunta `origen` («web» o «fijo»), `fecha` y el tipo. La conversión se muestra con «≈» y dos decimales. Descartados ExchangeRate-API abierta (obliga a atribuir, bloquea 20 minutos al pasar el límite y no deja redistribuir) y dejar solo el cambio fijo (el cambio en directo, con su reserva, da juego en la defensa).
6. **La moneda de la carta sale del símbolo o del código junto a los precios (supuesto 5).** `€`, `£`, `$`, `¥`, `EUR`, `GBP` y los demás de la tabla. Si la carta no trae ninguno, no se convierte, el plato no puede salir amarillo por precio y la respuesta dice que no sabe en qué moneda está la carta.
7. **La pregunta para el camarero, con plantillas (supuesto 7).** Una frase fija por idioma de la carta y por alérgeno o dieta («Questo piatto contiene glutine?»). El idioma de la carta lo da el LLM en la misma extracción y el código lo acepta solo si tiene plantilla para él. Si no la tiene, la pregunta sale en inglés. Descartado que el LLM la traduzca cada vez (puede traducir mal justo lo que afecta a la salud).
8. **La recomendación, compuesta por el código (supuestos 6 y 11).** Se dicen todos los verdes. El LLM recibe sus nombres y el destino del perfil y solo responde cuáles son típicos de ahí, y el código los pone primero con «típico de Roma». Los demás van del más barato al más caro. Los tres primeros llevan su porqué (vegetariano, sin gluten según la carta, el precio), que escribe el código, y los demás se nombran («También puedes pedir…»). **Historia.** Al principio Qwen escribía una línea por plato que el código filtraba (ingredientes, alérgenos, idioma, nombre repetido), y la voz se callaba los verdes que Qwen no daba por típicos. En la 6.2 en Colab casi todas sus líneas acababan descartadas y la voz se dejaba platos, así que el 07/12, con el recorte del código, la frase pasó a escribirla el código y Qwen solo responde qué es típico. Así el criterio 8 se cumple sin filtros.
9. **Foto que no vale, decidida por el código.** Si el OCR no lee ningún precio, o la confianza media de las líneas leídas queda por debajo de un umbral, Unlost dice que no ve una carta y pide otra foto, con el motivo en el registro. El umbral de confianza se fija con las fotos de la demo.
10. **`atender` llama a la carta.** Si la elección es `carta` y hay imagen, `atender` llama a `ver_carta(imagen, perfil, ...)`, que devuelve el texto hablado, la ruta de la foto marcada y lo que va al registro. Si no hay imagen, contesta que necesita ver la carta (supuesto 8). `Respuesta` gana `imagen_respuesta`. Los modelos de la carta (OCR, LLM y servicio de cambio) llegan como argumentos, igual que los de la base, para los tests.
11. **El registro gana un bloque `carta`.** Con los platos (nombre, precio, precio convertido, color y motivo), el cambio (`origen`, `fecha`, `tipo`), cómo se agruparon los platos (E o B) y el motivo si la foto no valía. La línea por petición no cambia de forma, solo añade este campo.
12. **Los modelos nuevos, en Colab.** EasyOCR para leer con posición (supuesto 3) y Pillow para pintar. Se cargan la primera vez que hacen falta, como Whisper y Qwen. El cargador de Qwen pasa a compartirse entre el clasificador y la carta para no tener el modelo dos veces en la GPU.

## Risks / Trade-offs

- [Muchas cartas no dicen nada de alérgenos y casi todo sale gris] → es lo que pide la historia (no adivinar), y cada gris trae su pregunta para el camarero. En la demo se usa una carta que marque algunos platos y otros no.
- [Las cartas de la UE suelen poner los alérgenos con números y una leyenda al pie] → fuera de alcance. Si el LLM no puede citar una frase del plato, sale gris. Se cuenta en la defensa como mejora.
- [Sin números, los platos se juntan solo por posición (B)] → falla con las cartas que ponen el precio arriba y la descripción debajo (Mama Eat). Es un límite conocido desde que se quitó A el 07/12.
- [La cita literal falla por errores del OCR (una letra cambiada)] → el plato sale gris, que es el fallo seguro. Si pasa mucho en Colab, se compara la cita sin tildes ni mayúsculas.
- [Frankfurter da el cambio del último día hábil, no del momento] → el registro y la respuesta dan la fecha. Para comparar con un presupuesto por plato basta.
- [EasyOCR tarda o no cabe junto a Whisper y Qwen en la T4] → se comprueba en la primera prueba en Colab. Si no cabe, se cambia en `lectura_carta.py` sin tocar las reglas.
- [El LLM dice que un plato es típico cuando no lo es] → no afecta a la salud ni al color, solo a la recomendación, y la línea no puede hablar de ingredientes.

## Migration Plan

Se hace en la rama `f1-carta`, con los tests en verde en cada commit, y se une a `main` con un PR que revisa Nikolas. Después se regenera el notebook y se prueba en Colab con las fotos de la demo.

## Supuestos (aceptados por el autor el 07/12 de forma provisional)

Se revisan después de probar la primera versión en Colab. Lo que cambie entra como tareas nuevas.

1. **Localizar cada plato con A+E y B de reserva** (decisión 2, de la idea §4.1). Por números si la carta los tiene, con el LLM agrupando líneas si no, y por posición si el LLM no devuelve algo válido. Desde el 07/12, solo E y B.
2. **Frankfurter como servicio de cambio.** Comprobado el 07/12. Respondió sin clave ni registro, su web dice que es gratis, sin cuotas diarias ni mensuales (solo un límite contra abusos) y que la atribución es opcional. `/v1` usa los tipos del Banco Central Europeo, unas 30 monedas entre las que están EUR, GBP, USD, JPY, KRW y THB, y da el cambio del último día hábil (el 07/12 daba el del 04/12). La tabla fija de reserva sale de esa misma llamada, con fecha 04/12/2026: 1 € = 0,83413 £ = 1,0801 $ = 173,95 ¥ = 0,9223 CHF.
3. **EasyOCR para leer la carta con la posición de cada línea.** Corre en local, lee italiano, español, inglés, francés y más, y da la caja y la confianza de cada línea. PaddleOCR y Florence-2 se quedan como alternativas si EasyOCR falla en Colab.
4. **El LLM solo afirma lo que cita** (decisión 3). Si la frase que da no está tal cual en la carta, cuenta como «no dice». Sin efecto desde el 07/12, porque el LLM ya no lee la carta.
5. **Moneda de la carta por el símbolo o el código** (decisión 6). Sin símbolo no se convierte y no hay amarillo por precio.
6. **«Típico del sitio» es típico del destino del perfil.** Lucía va a Roma y Tom a Lisboa. En la demo, Lucía mira una carta romana.
7. **Plantillas de la pregunta al camarero en italiano, español, inglés, francés, alemán y portugués**, para gluten, frutos secos y dieta vegetariana (lo que llevan los perfiles de la demo), y en inglés para cualquier otro idioma.
8. **Sin foto no hay carta.** Si el clasificador elige carta y no llega imagen, Unlost dice que necesita ver la carta. Leerla en voz alta sin foto está fuera de alcance.
9. **Ejemplos de la demo, con fotos y audios que hace el autor.** Cambiado por el autor el 07/12. En «Cómo funciona», `carta_preparada.png`, una carta de prueba hecha por nosotros, con Lucía (`c11`, criterios 1 a 4 y 7) y con Tom (`c12`, criterio 5). En «Pruebas con cartas reales de Roma», cuatro cartas de verdad con la pregunta de Lucía y sin colores esperados. Al final, el cartel del metro (`c13`, criterio 9). El criterio 6 (sin red) se prueba con su test y no en la demo, porque en Colab hay red.
10. **Un plato sin precio** sale verde si puede comerlo, con el motivo «sin precio en la carta».
11. **Hasta 3 recomendaciones con su porqué por voz**, para que la respuesta hablada no se haga larga. Los demás verdes se nombran (cambiado tras la 6.2).
