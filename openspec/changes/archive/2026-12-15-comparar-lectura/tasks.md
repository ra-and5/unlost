# Tasks

## 1. La lógica

- [x] 1.1 `scripts/comparar_lectura.py`: los lectores, las instrucciones de texto, el texto del OCR con sus cajas de 0 a 1000, casar los platos leídos con los esperados y las medidas por perfil (decisiones 1 y 4). Hecho cuando `tests/test_comparar_lectura.py` pasa sin GPU.
- [x] 1.2 Cargar, leer y liberar cada lector con `max_time`, y EasyOCR una vez por carta (decisión 2).

## 2. El cuaderno

- [x] 2.1 `scripts/hacer_comparar_lectura.py` genera `cuadernos/comparar_lectura.ipynb` con el código de `unlost/` y de `comparar_lectura.py`, la tabla y las fotos marcadas (decisiones 3 y 5). Hecho cuando el test comprueba que el cuaderno está al día.
- [x] 2.2 `docs/guia.md` lo cuenta.

## 3. Comprobación a mano (la marca el autor)

- [x] 3.1 Ejecutarlo en Colab (T4), guardar el ejecutado en `evidencias/` y llevar la tabla y una foto a la sección 7 del cuaderno de entrega.
  Hecho el 15/12 en la T4: Qwen3-VL-4B, el único sin verdes falsos (6 de 7 colores con los dos perfiles y 55 de los 56 platos de Rione 13, porque se corta en los 6.000 tokens); el 7B en 4 bits escribe los precios con coma y se queda sin memoria con Rione 13. Ejecutado en `evidencias/comparar_lectura.ipynb`, con las respuestas y las medidas en `evidencias/comparar_lectura/`.
