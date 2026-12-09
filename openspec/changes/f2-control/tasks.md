# Tasks

Cada tarea que añade un archivo a `unlost/` lo añade también a `ORDEN` en `scripts/exportar_notebook.py` y regenera el notebook.

## 0. Prueba de los supuestos (la marca el autor)

- [x] 0.1 Fotos `antes`, `despues_todo` y `despues_falta` de una bandeja y prueba en Colab de OWLv2 por texto y por imagen (y DINOv2 como plan B). Hecho cuando las puntuaciones de lo que está y de lo que falta están apuntadas y se han elegido los dos umbrales (supuestos 1 a 3). Hecho el 09/12: OWLv2 por imagen no sirve y se usa DINOv2 (decisión 3).

## 1. Modelos

- [x] 1.1 `unlost/owl.py` con `detectar` y `limpiar`, cajas en píxeles de la imagen original y el modelo cargado la primera vez que hace falta (decisiones 1 y 3). Hecho cuando los tests siguen en verde sin torch ni transformers instalados.
- [x] 1.2 `unlost/vectores.py` con los vectores de CLIP y DINOv2, `parecido` y `mas_parecido` (decisiones 1 y 3). Hecho cuando `tests/test_vectores.py` pasa sin torch ni transformers instalados.

## 2. Lógica del control

- [x] 2.1 `unlost/control.py` con el emparejamiento uno a uno y el estado de cada objeto a partir de su parecido y los dos umbrales (decisiones 3 y 4). Hecho cuando `tests/test_control.py` pasa con los criterios 3, 4, 5 y 7 con vectores de mentira.
- [x] 2.2 Los objetos de más (decisión 5). Hecho cuando `tests/test_control.py` pasa con el criterio 6 y con los dos tipos de trozo que no cuentan (uno parecido a un objeto de antes y uno metido en un objeto reconocido).
- [x] 2.3 Los avisos y las frases en `es` y `en` (decisiones 6 y 7). Hecho cuando `tests/test_control.py` pasa con los criterios 1, 2 y 10.
- [x] 2.4 Guardar y leer la bandeja de antes (decisión 2). Hecho cuando `tests/test_control.py` pasa con el criterio 8 (sin bandeja guardada) y con la bandeja borrada después de comparar.

## 3. Asistente

- [ ] 3.1 `ver_bandeja` y la llamada desde `atender`, con la foto que no vale y el bloque `control` en el registro (decisiones 8 y 10). Hecho cuando `tests/test_asistente.py` pasa con los criterios 9 y 11 y con «control» sin imagen.
- [ ] 3.2 La foto de antes marcada en `salidas/` (decisión 9). Hecho cuando `tests/test_asistente.py` comprueba que se guarda con el nombre del audio.

## 4. Demo

- [ ] 4.1 Ejemplos del control en `ejemplos/ejemplos.json` con su foto y el notebook regenerado. Hecho cuando `tests/test_exportar.py` pasa.
- [ ] 4.2 Fotos y audios de la demo (lo hace el autor).
- [ ] 4.3 Ejecutar el notebook en Colab y comprobar los criterios con fotos de verdad (lo hace el autor). Apuntar el resultado en `docs/decisiones.md`.
