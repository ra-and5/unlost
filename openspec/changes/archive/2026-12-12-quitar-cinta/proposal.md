# Proposal

## Why

Como viajero, quiero que Unlost elija solo entre lo que de verdad sabe hacer, para que no me prometa mirar la cinta de equipajes cuando esa funcionalidad no existe.

En la S3 (10/12) el profesor pidió tres funcionalidades muy distintas y bien hechas antes que cuatro regulares, y veía la cinta como una extensión del control (OWLv2 + CLIP otra vez). Decidimos quitarla (`docs/decisiones.md`, «Tras la S3»). Su rama, `f3-cinta`, solo tenía la propuesta. Este cambio va en `main` antes que `donde-video` y `carta-plato`, para que las dos partan del clasificador de tres.

## What Changes

- **BREAKING** La opción `cinta` desaparece. Las opciones son `carta`, `control` y `donde` (más `ninguna` y `duda`).
- La pregunta al LLM deja de describir la cinta y pierde sus dos frases resueltas. La del control ya no tiene que separarse de la cinta.
- Los mensajes de confirmación, de duda y de «no lo sé hacer» dejan de nombrar la cinta, en español e inglés. «No lo sé hacer» recuerda tres cosas.
- Los criterios 2 («¿Ya sale mi maleta?») y 6 («Mira mi maleta») pasan a esperar `ninguna`, porque Unlost ya no mira la cinta.
- El límite conocido del criterio 6 (cinta con 1,00 en vez de duda) deja de existir y sale del notebook.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `eleccion-funcionalidad`: sin la cinta. Los escenarios 2 y 6 pasan a «no lo sé hacer».
- `registro-peticiones`: la lista de funcionalidades del registro pierde `cinta`.

## Fuera de alcance

- El umbral, el modelo y la forma de puntuar. No se tocan.
- Usar Qwen3-VL para entender la orden (decidido que no, 10/12).
- La prueba a ciegas (`ejemplos/libres.json`): ninguna frase espera `cinta`.
- Lo que el cambio `cuatro-funcionalidades` ya archivó. Queda como historia.
- Probar en Colab. Lo hace el autor a mano.

## Impact

`unlost/clasificador.py`, `ejemplos/ejemplos.json`, `tests/test_clasificador.py`, `tests/test_asistente.py`, `tests/test_exportar.py`, `scripts/exportar_notebook.py`, el notebook regenerado, el README, `docs/guia.md` y `docs/decisiones.md`.
