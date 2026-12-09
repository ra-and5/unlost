# Tasks

Cada tarea deja `pytest` en verde y el notebook regenerado con `python scripts/exportar_notebook.py` si toca algo que va en él. Los tests no cargan Qwen3-VL. Usan un lector de mentira que devuelve un JSON fijo.

## 1. Leer la carta con Qwen3-VL

- [x] 1.1 Escribir en `unlost/lectura_carta.py` la tabla del reglamento, `NUMERO_DE_ALERGIA`, `numeros_del_reglamento` y `leer_alergenos`, y lo que dice cada plato de las alergias del perfil (decisión 3, supuestos 7 y 8). Hecho cuando pasa `tests/test_lectura_carta.py`, reescrito con estos casos.
  - «1, 7, 8» para Tom da no apto (criterio 3).
  - «4pz, 3, 7» para Lucía da apto e ignora «4pz» (criterio 4).
  - Sin alérgenos, o solo «4pz», da «no dice» (criterio 5).
  - «(1,3,7)», «1-3-7» y «1 · 7» se leen igual.
  - El 15 y el 0 se ignoran.
  - Una alergia que no está en la tabla da «no dice».
- [x] 1.2 Leer la dieta con el ingrediente y las cajas (decisiones 4 y 5, supuesto 4). Hecho cuando `tests/test_lectura_carta.py` pasa con estos casos.
  - «no» por «guanciale», con guanciale en la descripción, da no apto.
  - «no» por «pollo», sin pollo en el plato, da «no dice» y lo apunta (criterio 6).
  - «sí» da apto.
  - Un valor raro da «no dice».
  - Tom, sin dieta, no la mira.
  - Una caja de 0 a 1000 se pasa a píxeles.
  - Una caja al revés o con 3 números da `None`.
  - Una caja que se sale un poco de la foto se recorta.
- [x] 1.3 Escribir `platos_de_la_respuesta`, que va del JSON del modelo a platos, idioma, moneda y motivo de la foto que no vale (decisiones 2, 7 y 8). Hecho cuando `tests/test_lectura_carta.py` pasa con estos casos.
  - Un JSON de dos platos da sus precios. El precio por sección ya viene repetido del modelo (criterio 2).
  - La moneda «€» da `EUR`.
  - Un idioma que no está en los seis da `None`.
  - Una lista vacía, una respuesta sin JSON o una sin ningún precio dan su motivo (criterio 9).
  - Una respuesta cortada en mitad del tercer plato da los dos primeros, con su idioma y su moneda, y marca que se cortó (decisión 7).
- [x] 1.4 Escribir `leer_con_qwen_vl` con el prompt, la carga en float16 y la liberación en un `finally`, con el import dentro (decisión 6, supuestos 1, 3 y 6). Hecho cuando los tests siguen en verde sin `transformers` ni `torch` instalados. `tests/test_lectura_carta.py` pasa con un `transformers` y un `torch` de mentira inyectados en `sys.modules`, y comprueba estas cosas.
  - Que se pide `float16`.
  - Que no hay muestreo.
  - Que se llama a `torch.cuda.empty_cache()` también cuando la generación lanza un error (criterio 8).

## 2. Unlost con la carta nueva

- [x] 2.1 Cambiar `ver_carta` para que use `leer_con_qwen_vl` y `platos_de_la_respuesta`. Al mismo tiempo, quitar `unlost/frases_carta.py`, `tests/test_frases_carta.py`, `tests/datos_ocr.py` y lo que leía con EasyOCR, mover `IDIOMAS_FRASES` a `carta.py` como `IDIOMAS_CARTA`, quitar del script del cuaderno la comparación de modelos con sus tests, porque usa el OCR, y añadir el aviso del camarero (decisiones 1, 9 y 10). El registro de la carta queda con el modelo y los campos nuevos de cada plato. Hecho cuando `tests/test_asistente.py` pasa con un lector de mentira con estos casos.
  - Lucía con colores, recomendación y foto marcada.
  - Tom en libras.
  - El cambio fijo.
  - El cartel con la lista vacía y el lector que falla (criterio 9).
  - Un plato sin caja que sale en la voz y en el registro, pero no en la foto.
  - El aviso del camarero al final en los dos idiomas, que no sale cuando la foto no vale (criterio 7).
  - El registro con alérgenos escritos, números, ignorados, vegetariano e ingrediente, y si la respuesta se cortó (criterio 10).

  Además, `grep -rn "easyocr\|frases_carta" unlost tests` no encuentra nada.
- [x] 2.2 Escribir `scripts/hacer_carta_preparada.py` y rehacer `ejemplos/carta_preparada.png` con números y leyenda (decisión 11). Guardar en `tests/` el JSON que se espera del modelo con esa carta y cambiar los colores esperados de `ejemplos/carta.json`. Hecho cuando pasa `test_criterio_6_la_carta_preparada_da_los_colores_esperados` con los colores nuevos para Lucía y para Tom, y la imagen nueva enseña los 7 platos con su lista de números, salvo el 3.

## 3. Cuaderno y documentación

- [x] 3.1 Hacer estos cambios en `scripts/exportar_notebook.py` (decisión 12, supuestos 4 y 9).
  - `INSTALACION` con `transformers>=4.57 torchvision` y sin `easyocr`.
  - `ORDEN` sin `frases_carta`.
  - Los textos de la historia de Qwen2.5 con la línea que lleva a Qwen3-VL.
  - Los límites de las cartas reales con lo de Rione 13 en local («4pz», La gialla sin el 8 y Napoli sin el 14).
  - El límite del «sí» vegetariano, que no se puede comprobar en el texto y es el error peligroso, porque Lucía comería carne (supuesto 4).

  Hecho cuando `tests/test_exportar.py` pasa y el notebook regenerado no nombra EasyOCR fuera de la historia.
- [x] 3.2 Poner al día README, `docs/guia.md` y `docs/decisiones.md` con un apartado `carta-qwen-vl` que tenga las decisiones, las opciones descartadas y la prueba en local del 09/12. El contexto de `openspec/config.yaml` dice que la carta la lee un modelo de visión. Hecho cuando ningún documento dice que la carta se lee con EasyOCR fuera de la historia, y `openspec validate carta-qwen-vl --strict` sale en verde.

## 4. Unir con dónde estoy

- [x] 4.1 Cuando el PR #5 (`f2-donde`) esté unido, traer `main` a `carta-qwen-vl` y resolver los conflictos de `asistente.py`, `exportar_notebook.py`, la instalación y la documentación. La instalación queda con `geoclip`, `staticmap`, `transformers>=4.57` y `torchvision`. Hecho cuando pasan todos los tests y `openspec validate --strict` sale en verde.

## 5. Comprobación a mano (la marca el autor)

- [ ] 5.1 Ejecutar el notebook en Colab con GPU (T4) y comprobar estas cosas.
  - Qwen3-VL carga en float16 y no da texto sin sentido.
  - Cabe en la T4 con Whisper, Qwen2.5 y GeoCLIP, y se libera al acabar.
  - La carta preparada da los colores esperados a Lucía y a Tom con el modelo de verdad.
  - Las cajas caen sobre los platos.
  - El cartel del metro pide otra foto.
  - Rione 13 da sus platos y precios.

  Apuntar el tiempo de carga y de lectura de cada carta y lo que falle de las cartas reales.

## Workflow follow-up

- Abrir el PR a `main` con Nikolas de revisor cuando la 5.1 esté hecha, y archivar `carta-qwen-vl` cuando esté unido.
