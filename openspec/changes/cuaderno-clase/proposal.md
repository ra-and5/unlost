# Proposal

## Why

El cuaderno de entrega de `cuaderno-final` cuenta todo, pero es largo (unas 5.000 palabras de texto) y no se parece al cuaderno de la asignatura (`Practica_HCI.ipynb`), que es con el que el profesor lo va a comparar. Además, en Colab no se veía el diagrama: Colab pierde los adjuntos del markdown y el profesor pone las imágenes en base64 dentro del texto.

## What Changes

- **Portada como la del profesor**: el título, 3-4 líneas de qué es Unlost, el diagrama del pipeline, la entrada y la salida en viñetas y la historia en 4-5 viñetas. Sin índice ni tabla de la historia.
- **Cada parte con la forma de la asignatura**: `## <emoji> <Modelo> – <qué hace>` y 1-2 frases, y debajo el código plegado y su salida.
- **«Cómo llegamos» con una sola foto** y 2-3 viñetas, y el enlace a su cuaderno de `evidencias/`, donde está todo lo que probamos ya ejecutado.
- **Una celda corta de métricas por parte** con las de clase (el WER de Whisper, la matriz de confusión y precision/recall) y una línea que la lee. Lo que no se puede medir con los ejemplos que hay no sale.
- **Las imágenes dentro del markdown, en base64** (`data:image/jpeg;base64,…`), como el profesor, en vez de adjuntos.
- **Entre 600 y 1.200 palabras de markdown en total**, con frases cortas y las palabras de clase (pipeline, flujo, entrada, salida).
- Menos ejemplos: los que cuentan algo nuevo. El resto está ejecutado en `evidencias/`.
- Fuera «En resumen» y «Para profundizar». Cada parte enlaza su evidencia, y la T4 y cómo trabajamos quedan en `docs/guia.md` y el README.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: la portada, la forma de cada parte, las métricas de clase, las imágenes en base64 y la longitud del cuaderno de entrega.

## Fuera de alcance

- Cambiar lo que hace Unlost. Ningún `.py` de `unlost/` cambia.
- Los cuadernos por partes de `cuadernos/` y los ejecutados de `evidencias/`, que siguen como están.
- La ejecución definitiva en Colab, que se hace a mano después (la tarea 3.1 de `cuaderno-final` pasa aquí).

## Impact

`scripts/exportar_notebook.py`, `scripts/partes/` (`general.py`, `comun.py` y las cuatro piezas), sus tests, `docs/entrega/` (las fotos, ya reducidas) y `entrega/unlost.ipynb`. `cuaderno-final` se archiva antes, porque este cambio modifica sus requisitos.
