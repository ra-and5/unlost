# Tasks

## 1. Clasificador

- [x] 1.1 `unlost/clasificador.py` con las opciones `carta`, `cinta`, `preparar` y `album`, la pregunta al LLM con las cuatro descripciones y los mensajes en `es` y `en` (confirmación, duda y «no lo sé hacer» con las cuatro cosas). Hecho cuando `tests/test_clasificador.py` pasa con las opciones nuevas, la duda entre cinta y preparar (criterio 6) y el texto de cada mensaje en los dos idiomas.

## 2. Imagen y salidas

- [x] 2.1 `atender` recibe `imagen=None`, guarda la respuesta hablada en `salidas/<nombre del audio>.mp3` y apunta `imagen` y `audio_respuesta` en el registro. `salidas/` va al `.gitignore`. Hecho cuando `tests/test_asistente.py` pasa con un test por criterio (1 a 10, con el 2 y el 3 nuevos), uno de «Dos peticiones no se pisan» y uno que comprueba que la imagen llega al registro.
- [x] 2.2 Comentarios de `perfil.py` y `asistente.py` con el nombre de cada funcionalidad en vez de F1, F2 y F3. Hecho cuando `grep -rn "timo\|F2\|F3" unlost/` no devuelve nada y los tests siguen en verde.

## 3. Ejemplos y notebook

- [x] 3.1 `ejemplos/ejemplos.json` y `ejemplos/libres.json` con los criterios nuevos (supuestos 1 a 4 del design), los audios del timo fuera y `ver_ejemplo` pasando la imagen si el ejemplo la tiene. Hecho cuando `tests/test_exportar.py` pasa y el notebook regenerado tiene una celda por ejemplo nuevo.
- [x] 3.2 README y `docs/guia.md` al día (opciones nuevas, `salidas/` y el siguiente paso, abrir las ramas). Hecho cuando no queda ninguna mención a `timo` como opción del clasificador.

## 4. Comprobación a mano (la marca el autor)

- [x] 4.1 Grabar `c2_ya_sale_mi_maleta.wav`, `c6_mira_mi_maleta.wav` y `c10_diario_del_viaje.wav` en `ejemplos/`.
- [x] 4.2 Ejecutar el notebook en Colab y comprobar que los criterios 1 a 10 y la prueba a ciegas dan lo esperado, y que cada respuesta queda en `salidas/`.

## 5. Arreglos tras la prueba en Colab (06/12)

- [x] 5.1 `logprobs_llm` puntúa solo el primer token de cada opción (decisión 7 del design). Hecho cuando `tests/test_clasificador.py` pasa con los tokens reales de Qwen, una opción de tres tokens que ya no sale castigada y un error si dos opciones empiezan por el mismo token.
- [x] 5.2 libre_5 («¿Está bien el precio que me cobra por este plato?») pasa a esperar `carta`, porque el timo ya no existe. Hecho cuando `tests/test_exportar.py` pasa con la lista nueva y el notebook está regenerado.
- [x] 5.3 `PREGUNTA` de `unlost/clasificador.py` con ejemplos resueltos (few-shot) de las cinco opciones, con frases distintas de las de `ejemplos.json` y de la prueba a ciegas, que marquen la frontera entre cinta y preparar y entre ninguna y carta (decisión 8 del design). Hecho cuando `tests/test_clasificador.py` pasa con las cinco opciones cubiertas, cada ejemplo resuelto en la pregunta, las dos fronteras y ninguna frase de la demo ni de la prueba a ciegas.
- [x] 5.4 Corregir en `docs/guia.md` (apartado `clasificador.py`, «Por qué solo el primer token») lo que dio la segunda vuelta en Colab. Sumar los tokens o puntuar solo el primero dio las mismas seguridades, así que la suma no castigaba a las largas. El primer token se mantiene porque es más simple (una sola pasada del modelo). Hecho cuando la guía lo cuenta así y no queda la explicación del castigo.
- [x] 5.5 Corregir la misma explicación del castigo en el docstring de `logprobs_primer_token` (sale en el notebook), en la decisión 7 del design y en el test de `preparar` de `tests/test_clasificador.py`. Hecho cuando `grep -n "castig" unlost/ tests/` no devuelve nada, la decisión 7 cuenta la hipótesis y lo que la desmintió, los tests siguen en verde y el notebook está regenerado.

## Workflow follow-up

- Archivar el cambio cuando 4.2 esté marcada.
- Abrir `f1-carta` desde `main`.
