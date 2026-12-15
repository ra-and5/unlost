# Tasks

## 1. Unlost con el chino

- [x] 1.1 El yuan: 元, CNY, RMB y 人民币 en `MONEDAS`, el ¥ como CNY si la carta está en `zh`, y CNY en la tabla fija renovada con su fecha. Lo demuestran tests nuevos en `test_lectura_carta.py` y `test_cambio.py`.
- [x] 1.2 El chino como idioma de carta: `zh` en `IDIOMAS_CARTA`, sus tres preguntas al camarero y la cocina china. Lo demuestran tests nuevos en `test_carta.py`.
- [ ] 1.3 La pregunta al camarero con su traducción al idioma del perfil entre paréntesis, y sin ella si la carta está en su idioma. Lo demuestran tests en `test_carta.py`.

## 2. Las cartas

- [ ] 2.1 `scripts/hacer_carta_china_preparada.py` dibuja `ejemplos/2-carta/carta_china_preparada.png` con los ocho platos del diseño. Lo demuestran la imagen y un test de `pintar()` con los platos de la tabla que da los colores esperados de Lucía y Tom.
- [ ] 2.2 `ejemplos/2-carta/carta_deshixuan.jpg` (Commons, CC0) reducida a 2000 px, y su fuente y licencia en la guía. Lo demuestra el archivo en el repo.

## 3. El cuaderno aparte

- [ ] 3.1 `scripts/partes/otro_alfabeto.py` y lo esperado en `ejemplos/carta.json`, y el script escribe `cuadernos/carta-otro-alfabeto.ipynb`. Lo demuestran tests en `test_partes.py` y `test_exportar.py` (ejemplos que pide, ocho llamadas, celda de métricas, nada en la entrega).

## 4. Comprobación a mano (la marca el autor)

- [ ] 4.1 `cuadernos/carta-otro-alfabeto.ipynb` entero en Colab con GPU: los colores frente a lo esperado, la conversión en yuanes, la pregunta en chino y el plato de «El 1» y «The second one».

## 5. Después de Colab

- [ ] 5.1 Si sale bien, la carta preparada en chino entra en `2-carta` y en el cuaderno de entrega con una línea (el test de 950 palabras sigue en verde). Si falla, se apunta como límite en `docs/guia.md` y `docs/decisiones.md`.
