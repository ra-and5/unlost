# Proposal

## Why

Como autores de Unlost, queremos defender con cifras por qué la carta la lee un modelo de visión (Qwen3-VL-4B) y no EasyOCR con un LLM, para contestar a la pregunta del profesor en la S3: «¿por qué este y no este otro?».

La comparación del 07/12 no se guardó (se ejecutó en Colab sin copia y solo quedan las cifras apuntadas a mano) y medía piezas que ya no existen, como la tabla de frases. El 15/12 decidimos repetirla con el código de ahora: cinco lectores con la misma pregunta, las mismas reglas del código y las métricas de clase.

## What Changes

- Un cuaderno nuevo, `cuadernos/comparar_lectura.ipynb`, que no se entrega y se genera con `scripts/hacer_comparar_lectura.py`, como el del plato.
- Cinco lectores: EasyOCR con Qwen2.5-1.5B, Qwen2.5-3B y Qwen2.5-7B en 4 bits (el LLM recibe las líneas del OCR con su caja de 0 a 1000 y las mismas `INSTRUCCIONES` de `lectura_carta.py`, pero «de este texto»), Qwen3-VL-2B y Qwen3-VL-4B. Cada uno se carga, lee las dos cartas y se libera, con un tiempo máximo por carta.
- Todas las respuestas pasan por el mismo `platos_de_la_respuesta` y el mismo `pintar` que Unlost.
- Con la carta preparada, por perfil: platos leídos de 7, colores bien de 7, verdes falsos y precios bien. Por lector: tiempo de carga, de lectura y memoria de GPU. Con Rione 13, que no tiene verdad de referencia: platos leídos, cuántos con precio y la foto marcada.
- La lógica que no necesita GPU va en `scripts/comparar_lectura.py`, con sus tests.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `carta`: la decisión de leer con un modelo de visión queda medida frente a las alternativas.

## Fuera de alcance

- Tocar `unlost/`. Si cambia, el cuaderno de entrega ya ejecutado no se puede regenerar sin volver a Colab.
- Ejecutarlo en Colab y llevar la tabla y una foto al cuaderno de entrega (sección 7, en lugar de la tabla del 07/12). Lo hace el autor a mano, después.
- Las otras cartas reales (Da Enzo, Voglia di Pizza, Mama Eat).

## Impact

`scripts/comparar_lectura.py` (nuevo), `scripts/hacer_comparar_lectura.py` (nuevo), `cuadernos/comparar_lectura.ipynb` (nuevo), `tests/test_comparar_lectura.py` (nuevo) y `docs/guia.md`.
