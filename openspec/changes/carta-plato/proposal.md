# Proposal

## Why

Como viajero que mira una carta en otro idioma, quiero ver cómo es un plato que puedo comer antes de pedirlo, para saber qué me van a traer cuando el nombre no me dice nada.

En la S3 (10/12) el profesor dijo que la carta es un LLM con *prompting* y propuso añadirle un modelo pequeño de otro tipo, por ejemplo uno que genere la imagen del plato. El 12/12 comparamos en Colab SD-Turbo, SDXL-Turbo y SD 3.5 Medium con los 7 platos de la carta preparada y elegimos SD 3.5 Medium sin el codificador T5 (`docs/decisiones.md`, «La imagen del plato»).

## What Changes

- Al leer la carta, cada plato verde lleva un número, el mismo en la voz y en la foto marcada. Si hay verdes, Unlost pregunta si quiere ver alguno, antes de pedir que lo confirme con el camarero.
- Unlost guarda los verdes de esa carta (la pregunta pendiente) en `salidas/carta_pendiente.json`.
- Si en la petición siguiente el viajero dice un número («El 2», «the second one»), el código lo saca de lo que oye Whisper, sin una opción nueva en el clasificador, y SD 3.5 Medium dibuja ese plato con su nombre y su descripción de la carta.
- La imagen lleva escrito «Imagen orientativa» y la voz lo dice. Nunca cambia el color de un plato ni dice nada de alérgenos.
- El registro gana un bloque `plato`.

## Capabilities

### New Capabilities

Ninguna. Es parte de la carta.

### Modified Capabilities

- `carta`: los verdes llevan número, se guarda la pregunta pendiente y se dibuja el plato elegido.

## Fuera de alcance

- Dibujar platos que no son verdes. No tiene sentido enseñar un plato que el viajero no puede comer.
- Elegir el plato por su nombre («el cacio e pepe»). Solo por número.
- Usar la imagen para decidir nada. Los colores siguen saliendo solo de la carta.
- SD 3.5 Medium con el codificador T5: no cabe en la RAM del Colab gratuito.
- Probar en Colab y grabar los audios nuevos. Lo hace el autor a mano.

## Impact

`unlost/plato.py` (nuevo), `tests/test_plato.py` (nuevo), `unlost/carta.py` (el orden de los verdes y su número), `unlost/lectura_carta.py` (la descripción llega al registro), `ver_carta` y `atender` en `unlost/asistente.py`, `tests/test_carta.py`, `tests/test_asistente.py`, `scripts/partes/carta.py`, `ejemplos/carta.json` y un audio nuevo, y `docs/decisiones.md`.
