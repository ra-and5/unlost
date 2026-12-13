# Tasks

## 0. Elegir el modelo

- [x] 0.1 Comparar SD-Turbo, SDXL-Turbo y SD 3.5 Medium en Colab con los 7 platos de la carta preparada (`cuadernos/comparar_plato.ipynb`) y apuntar el elegido en `docs/decisiones.md`.

## 1. `plato.py`

- [x] 1.1 `frase_del_plato`, `numero_dicho` y la pregunta pendiente (guardar, leer y borrar), con sus tests (decisiones 2, 4 y 5). Hecho cuando `tests/test_plato.py` pasa sin GPU.
- [x] 1.2 `rotular` y `dibujar_con_sd35`, que carga sin T5 y libera la GPU también si falla (decisiones 1 y 6).

## 2. La carta

- [x] 2.1 `verdes_en_orden`, `tipicos_de` y `recomendacion` con `numerar` y `de_aqui` en `carta.py` (decisión 3). Hecho cuando los tests de antes siguen pasando y hay uno con los números.
- [x] 2.2 La descripción de cada plato llega al registro en `lectura_carta.py`.
- [x] 2.3 `ver_carta` numera los verdes en la voz y en la foto, pregunta y guarda la pregunta pendiente (criterios 1 y 5).
- [x] 2.4 `ver_plato` y `atender` con la pregunta pendiente (criterios 2, 3, 4, 6, 7, 8, 9 y 10), con modelos de mentira en `tests/test_asistente.py`.

## 3. Cuaderno y ejemplos

- [x] 3.1 Un audio «El uno» (Lucía) y otro «The second one» (Tom) en `ejemplos/`, los ejemplos en `ejemplos/carta.json` y las celdas en `scripts/partes/carta.py`, con `diffusers` en lo que instala.

## 4. Comprobación a mano (la marca el autor)

- [x] 4.1 Ejecutar `cuadernos/2-carta.ipynb` en Colab con la carta preparada y apuntar lo que salga en `docs/decisiones.md`. Hecho el 12/12 en la T4: los dos platos dibujados, 37 s de carga y 15 s de dibujo.
