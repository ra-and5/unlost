# Proposal

## Why

Como viajero con una alergia o una dieta, quiero que Unlost lea bien lo que la carta dice con todas las letras («senza glutine», «contiene glutine», «vegetariano», «carne») para que el color de cada plato no dependa de un modelo que se equivoca.

El 07/12 pasamos la carta preparada (`ejemplos/carta_preparada.png`) por EasyOCR y Qwen2.5-1.5B-Instruct, el LLM de la base, con los mismos ajustes que en Colab. El OCR y los platos salieron bien, pero Qwen no supo decir qué pone cada plato.

- **Toda la carta de golpe** (la extracción de `f1-carta`). Devolvió 3 platos de 7 y citó «contiene frutta a guscio» como motivo de que el carciofi no es vegetariano. Lucía solo tuvo bien el cacio e pepe, y a Tom todo le salió gris.
- **Plato a plato.** Encontró la frase buena («Senza glutine», «Carne d'agnello»), pero puso «no dice» en casi todo.
- **Puntuando sí, no o nada**, como el clasificador. Salió casi al azar, y a «contiene glutine» le dio «no».

El autor decidió el 07/12 que esas frases claras las lea el código con una tabla, como la leyenda de los números (`f1-leyenda-alergenos`), y que Qwen solo se use para lo que la tabla no cubra, siempre con su cita.

## What Changes

- Una tabla de frases por restricción (gluten, frutos secos y dieta vegetariana) en los seis idiomas de las preguntas al camarero (italiano, español, inglés, francés, alemán y portugués), con lo que dice que el plato es apto («senza glutine», «gluten free», «vegetariano») y lo que dice que no («contiene glutine», «carne», «guanciale», «pistacchio»).
- El código busca esas frases en el texto de cada plato y en las notas generales que valen para todos («Nessun piatto contiene frutta a guscio, tranne il n. 7»), respetando las excepciones de la nota.
- El idioma de la carta sale de las frases de la tabla que aparecen, sin preguntarlo al LLM.
- Qwen solo se pregunta por los platos que la tabla deja sin aclarar y que no están ya en rojo. Su cita tiene que estar en la carta y además nombrar la restricción («glutine», «vegetariano»…), para que no cuelen citas como «Trattoria Unlost».
- El notebook enseña el intento con Qwen 1.5B y sus fallos antes de la tabla, y trae una celda que compara Qwen 1.5B, 3B y 7B en 4 bits con la carta preparada, para ejecutar en Colab.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `carta`: lo que la carta dice de cada plato sale primero de la tabla de frases y solo después del LLM.

## Fuera de alcance

- Frases que no son de las restricciones de los perfiles de la demo. La tabla se amplía con filas.
- Idiomas fuera de los seis. Ahí solo queda Qwen con su cita.
- Entender ingredientes que no se nombran («farina» como gluten). Unlost no adivina.
- Cambiar el LLM de la base. La comparación de modelos es solo eso, una comparación.

## Impact

- `unlost/frases_carta.py` nuevo, con la tabla y su lectura.
- `unlost/lectura_carta.py`: `leer_lo_que_dice` solo pregunta por lo que falta y comprueba que la cita nombra la restricción.
- `unlost/asistente.py`: `ver_carta` lee primero las frases.
- `scripts/exportar_notebook.py`: el intento con Qwen 1.5B y la celda de comparación de modelos.
- Tests, `docs/guia.md`, README y `docs/decisiones.md`.
