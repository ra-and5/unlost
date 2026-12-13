# Proposal

## Why

Como viajero, quiero grabar unos segundos de lo que tengo alrededor y que Unlost me diga dónde estoy, porque un vídeo enseña varios ángulos y una foto sola de un sitio genérico se pierde.

En la S2 el profesor dijo que las notas más altas serían para quien tuviera vídeo, y tras la S3 (10/12) el vídeo pasó a ¿dónde estoy? (`docs/decisiones.md`, «El vídeo va en ¿dónde estoy?»). Es la única funcionalidad en la que el vídeo aporta información y no es un adorno.

## What Changes

- `atender` ya recibía en `imagen` una foto o un vídeo. ¿Dónde estoy? reconoce el vídeo por la extensión y lo lee fotograma a fotograma.
- Se saca un fotograma por segundo, como mucho 10, repartidos por todo el vídeo.
- GeoCLIP da el punto más probable de cada fotograma. El código elige el punto con más fotogramas a menos de 25 km (el centro) y duda si no coinciden más de la mitad.
- El mapa enseña el punto de cada fotograma, con el centro en rojo.
- El registro apunta cuántos fotogramas se miraron y cuántos coinciden.
- Con la foto no cambia nada.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `donde`: acepta vídeo.

## Fuera de alcance

- Seguir objetos entre fotogramas o juntar los vectores de GeoCLIP. Se junta por votación, que se explica en una frase.
- El vídeo en la carta y el control (descartado el 10/12).
- Probar en Colab. Lo hace el autor a mano.

## Impact

`unlost/donde.py`, `ver_donde` en `unlost/asistente.py`, `tests/test_donde.py`, `tests/test_asistente.py`, `scripts/partes/donde.py`, un vídeo en `ejemplos/` y los cuadernos regenerados.
