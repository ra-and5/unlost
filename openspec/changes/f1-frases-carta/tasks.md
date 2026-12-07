# Tasks

Cada tarea que añade un archivo a `unlost/` lo añade también a `ORDEN` en `scripts/exportar_notebook.py` y regenera el notebook.

## 1. La tabla de frases

- [x] 1.1 `unlost/frases_carta.py` con `FRASES_CARTA` y la lectura del texto de cada plato, con las negaciones fuera, lo que lleva ganando y el idioma de la carta (decisiones 1 a 4 y 6, supuestos 1 y 3). Hecho cuando `tests/test_frases_carta.py` pasa con los criterios 1, 2 y 4, una frase en cada uno de los seis idiomas, «pasta senza glutine» que no es gluten, «pistacchio» como frutos secos y el idioma de la carta preparada.
- [x] 1.2 Las notas generales con su excepción (decisión 5, supuesto 2). Hecho cuando `tests/test_frases_carta.py` pasa con el criterio 3, la nota tal cual la leyó el OCR («tranne il n _ 7 .»), una nota con excepción sin números y «tutti i piatti sono senza glutine».

## 2. Qwen para lo que falta y asistente

- [x] 2.1 `leer_lo_que_dice` pregunta solo por lo que falta y acepta solo citas que nombran la restricción (decisión 7, supuesto 4). Hecho cuando `tests/test_lectura_carta.py` pasa con el criterio 5, un plato en rojo por el que no se pregunta y los tests de antes en verde.
- [x] 2.2 `ver_carta` lee primero la tabla, las notas y la leyenda, y después Qwen para lo que falta (decisión 8). Hecho cuando `tests/test_asistente.py` pasa con el criterio 6, las líneas reales del OCR de la carta preparada, Lucía y Tom, y un LLM que no responde.
- [x] 2.3 Pasar a Qwen las notas generales de la carta, no solo los platos. Sale de la comparación de modelos de la 6.2, donde Tom sacaba 0 de 7 con los tres Qwen. La nota del pie es lo único que dice que los platos del 1 al 6 no llevan frutos secos, y Qwen no la veía. Con la nota, Qwen 1.5B sigue dando 0 de 7 en la CPU, porque responde con los nombres de los platos como claves en vez de «frutos secos». Hecho cuando `tests/test_lectura_carta.py` pasa con la nota en lo que recibe el LLM y en el prompt de Qwen.

## 3. Notebook y documentación

- [x] 3.1 El intento con Qwen 1.5B y la celda de comparación de modelos en el notebook (decisiones 9 y 10, supuesto 5). Hecho cuando `tests/test_exportar.py` pasa con la celda del intento antes de los ejemplos de la carta y la comparación ejecutada con modelos de mentira (la tabla de modelo, aciertos y tiempo de carga).
- [x] 3.2 README, `docs/guia.md` y `docs/decisiones.md` con la tabla de frases. Hecho cuando la guía tiene el apartado y decisiones.md la fila.

## 5. Recorte del código (decidido por el autor el 07/12)

El profesor avisó en clase de que el código largo generado por IA se nota y de que tiene que ser lo más simple posible para defenderlo. La carta eran 1.062 líneas. Cada punto, un commit, y ningún criterio sin test.

- [x] 5.1 La frase de la voz la escribe el código («típico de Roma») y Qwen solo dice qué platos son típicos. Se quitan la línea de Qwen y sus filtros. Hecho cuando `tests/test_carta.py` pasa con los criterios 7 y 8 y con lo que Qwen diga de más fuera de la voz.
- [x] 5.2 Qwen deja de leer lo que dice cada plato. Lo lee solo el código con la tabla, las notas y la leyenda, y el idioma de la carta sale de las frases. La lectura con Qwen que se midió se queda en `cuadernos/comparar_modelos.ipynb`. Hecho cuando el criterio 8 de `f1-carta` (lo que la carta no dice no se adivina) tiene su test en `tests/test_frases_carta.py`, los colores de la carta preparada salen sin LLM en `tests/test_asistente.py` y la comparación sigue funcionando con modelos de mentira.
- [x] 5.3 Qwen deja de agrupar las líneas en platos (el camino A y sus validaciones). Quedan el número del plato (E) y la posición (B). Hecho cuando `tests/test_lectura_carta.py` pasa con E, B y los números que no van en orden.
- [x] 5.4 Juntar lo repetido. Una sola forma de buscar palabras enteras (`entera`), la leyenda con las palabras de la tabla de frases en vez de su propia tabla y la moneda sin variantes de mayúsculas. Hecho cuando los tests de la leyenda, de las frases y de los precios pasan sin cambiar.
- [x] 5.5 Docstrings y comentarios cortos, una línea donde baste. La historia de cada arreglo va en `docs/decisiones.md` y en los `design.md`, no en el código. Hecho cuando los tests pasan sin cambiar.
- [x] 5.6 Ordenar los archivos por lo que hacen. `lectura_carta.py` con el OCR, los precios y los platos, `frases_carta.py` con la tabla, las notas y la leyenda, y `carta.py` con el color, la pregunta al camarero y la voz, con la llamada a Qwen. Los tests van con su archivo. Hecho cuando todos los tests pasan y ningún nombre se repite en el notebook.
- [x] 5.7 Preguntar a Qwen por la cocina del país del idioma de la carta y no por el destino del perfil, y decirlo en el idioma del viajero («típico de Italia», «a typical Italian dish»). Sale de la comprobación del recorte, donde a Tom le salió la amatriciana «typical of Lisboa». Hecho cuando `tests/test_carta.py` pasa con la amatriciana y Tom.

## 4. Comprobación a mano (la marca el autor)

- [x] 4.1 En Colab, la carta preparada con los colores esperados ✓ y la tabla de la comparación de modelos.
