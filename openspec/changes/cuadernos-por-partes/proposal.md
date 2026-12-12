# Proposal

## Why

Como equipo, queremos probar cada pieza de Unlost por separado, para no cargar siete modelos y gastar el cupo de GPU de Colab cuando solo queremos ver el clasificador.

El 11/12, al probar `quitar-cinta`, ejecutar el cuaderno entero gastó el cupo de GPU y en CPU tardó horas, porque para ver los criterios del clasificador había que instalar y cargar también la carta, ¿dónde estoy? y el control. Además, el cuaderno que se entrega tiene que contar la historia como pide la guía (§8, «Cómo será el notebook final»): una parte principal corta y unos anexos para profundizar. Con las mismas piezas se pueden generar las dos cosas.

## What Changes

- El exportador se parte en piezas, una por parte de Unlost (`scripts/partes/`): la base, la carta, ¿dónde estoy? y el control. Cada una dice qué instala, qué ejemplos necesita, su parte principal y su parte a fondo.
- Se generan cuatro cuadernos por partes en `cuadernos/` (`1-base`, `2-carta`, `3-donde` y `4-control`). Cada uno instala y pide solo lo suyo. Son para trabajar y no se entregan.
- El cuaderno de entrega (`entrega/unlost.ipynb`) pasa a tener portada con índice, preparación, el código, la parte principal de cada pieza, un resumen y los anexos, enlazados en los dos sentidos.
- La celda de los ejemplos pide los archivos que falten de ese cuaderno, diciendo cuáles, y no solo cuando no está la carpeta.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: el cuaderno de entrega con parte principal y anexos, los cuadernos por partes y la subida de los archivos que faltan.

## Fuera de alcance

- El código de `unlost/`. No se toca.
- El vídeo de ¿dónde estoy? y la imagen del plato. Cada rama añadirá lo suyo en su pieza (`scripts/partes/donde.py` y `scripts/partes/carta.py`).
- Comparaciones que no se han medido (Whisper base frente a small). No se escribe nada sin dato.
