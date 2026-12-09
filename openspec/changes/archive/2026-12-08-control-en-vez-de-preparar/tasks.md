# Tasks

## 1. Clasificador

- [x] 1.1 `unlost/clasificador.py` con la opción `control` en vez de `preparar`, la pregunta al LLM con su descripción y sus dos frases resueltas, y los mensajes en `es` y `en`. Hecho cuando `tests/test_clasificador.py` y `tests/test_asistente.py` pasan con `control`, la duda entre cinta y control (criterio 6) y el texto de cada mensaje en los dos idiomas.

## 2. Ejemplos y notebook

- [x] 2.1 `ejemplos/ejemplos.json` con los criterios 3 y 7 del control (supuestos 1 y 3), los audios de `preparar` fuera y el notebook regenerado. Hecho cuando `tests/test_exportar.py` pasa, salvo los audios que faltan por grabar y libre_3.
- [x] 2.2 README y `docs/guia.md` al día (reparto, opciones y criterio 6). Hecho cuando no queda `preparar` como opción del clasificador fuera del historial.

## 3. Comprobación a mano (la marca el autor)

- [x] 3.1 Grabar `c3_mira_la_bandeja.wav`, `c3_esta_todo_en_la_bandeja.wav` y `c7_me_he_dejado_algo.wav` en `ejemplos/`.
- [x] 3.2 Ejecutar el notebook en Colab y comprobar que los criterios 1 a 10 dan lo esperado, sobre todo la frontera entre cinta y control.
