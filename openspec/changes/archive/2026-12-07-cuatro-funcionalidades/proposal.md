# Proposal

## Why

Como viajero, quiero que Unlost elija entre las cuatro cosas que de verdad sabe hacer, para que cada petición llegue a la funcionalidad que toca.

La base se construyó con carta, timo y maleta. El 04/12 se eligieron las cuatro funcionalidades definitivas (la carta, tu maleta en la cinta, haz la maleta y álbum del viaje) y el timo se cayó el 03/12. Este cambio va en `main` antes de abrir las ramas, para que cada una parta de la misma base y nadie resuelva por su cuenta cómo llega la imagen ni dónde se guardan las salidas.

## What Changes

- **BREAKING** El clasificador elige entre `carta`, `cinta`, `preparar` y `album` (más `ninguna` y `duda`). Sale `timo` y `maleta` pasa a llamarse `preparar`, para que no se confunda con la cinta, que también va de maletas.
- La pregunta al LLM describe las cuatro funcionalidades. La cinta y preparar se distinguen por lo que quiere hacer el viajero (esperar su maleta en el aeropuerto frente a hacerla en casa), no por la palabra «maleta».
- Los mensajes de confirmación, de duda y de «no lo sé hacer» hablan de las cuatro funcionalidades, en español e inglés.
- `atender` recibe también la ruta de lo que ven las gafas (una foto o un vídeo) y la apunta en el registro. La base no la usa todavía. Cada funcionalidad la usa en su rama.
- Cada petición guarda su respuesta hablada en un archivo propio dentro de `salidas/`, con el nombre del audio de entrada, en vez de pisarse en `respuesta.mp3`. Hace falta para el comprimido de la entrega.
- Los ejemplos de la demo cambian: fuera los del timo, entran los de la cinta y el álbum, y el criterio 6 tiene una frase ambigua nueva entre la cinta y preparar.
- El perfil no pierde campos. Solo se ponen al día los comentarios que decían F1, F2 y F3.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `eleccion-funcionalidad`: las opciones pasan a ser carta, cinta, preparar, album y ninguna, con sus criterios nuevos.
- `registro-peticiones`: la línea del registro incluye la imagen o el vídeo de la petición y usa las opciones nuevas.
- `voz`: la respuesta hablada de cada petición se guarda en su propio archivo.
- `notebook-entrega`: la demo pasa la imagen a cada ejemplo y deja sus salidas en `salidas/`.

## Fuera de alcance

- Lo que hace cada funcionalidad con la imagen o el vídeo. Va en su propia historia y en su rama.
- Elegir la funcionalidad mirando la imagen. Se sigue eligiendo solo por la frase.
- La imagen marcada de salida. Cada funcionalidad la guardará en `salidas/` con el mismo nombre que su audio.
- Grabar los audios nuevos y probarlos en Colab. Lo hace el autor a mano.
- Cambiar el umbral de 0,7. Se revisa después de la prueba en Colab.

## Impact

`unlost/clasificador.py`, `unlost/asistente.py`, `unlost/voz.py`, `unlost/perfil.py` (comentarios), `scripts/exportar_notebook.py`, `ejemplos/ejemplos.json`, `ejemplos/libres.json`, sus tests, el README y la guía. Las ramas de cada funcionalidad salen de `main` después de este cambio.
