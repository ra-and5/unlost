# Tasks

## 1. Leer la leyenda

- [x] 1.1 `leyenda_de_alergenos(lineas, perfil)` en `unlost/lectura_carta.py`, con `PALABRAS_LEYENDA` para gluten y frutos secos (decisiones 1 y 2, supuestos 1 y 2). Hecho cuando `tests/test_lectura_carta.py` pasa con las líneas de la leyenda de Voglia di Pizza y de Rione 13, una carta sin cabecera de alérgenos, «(5) peanuts» que no cuenta como frutos secos y un número fuera del 1 al 14.
- [ ] 1.2 `numeros_de_alergenos(texto)` y `aplicar_leyenda(platos, leyenda)` (decisiones 3, 4 y 5, supuestos 3, 4 y 5). Hecho cuando `tests/test_lectura_carta.py` pasa con los criterios 1 a 5, «(2pz)», «- 7,00» y «€14,50» que no son listas, y varias listas en un mismo plato.

## 2. Asistente y documentación

- [ ] 2.1 `ver_carta` aplica la leyenda después de la extracción y el registro gana `leyenda` (decisión 6). Hecho cuando `tests/test_asistente.py` pasa con una carta de mentira con leyenda y números (criterio 6, colores y citas en el registro) y los tests de antes en verde.
- [ ] 2.2 README y `docs/guia.md` con la leyenda (qué hace, sus reglas y lo que no hace). Hecho cuando la guía tiene el apartado de la leyenda y el README la cuenta en el estado.

## 3. Comprobación a mano (la marca el autor)

- [ ] 3.1 En Colab, con `carta_rione_13.jpg` y `carta_voglia_di_pizza.jpg`, comprobar que el OCR lee la leyenda y los números y que los platos sin el 1 no salen grises para Lucía.
