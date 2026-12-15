# Design

## Contexto

Unlost lee la carta con Qwen3-VL-4B (`unlost/lectura_carta.py`): el modelo copia lo que ve en JSON y el código decide los colores. La alternativa que se descartó el 09/12 era EasyOCR más un LLM. La única medida que queda de entonces son tres cifras apuntadas a mano del 07/12, con un código que ya no existe.

## Decisiones

1. **Cinco lectores, misma pregunta.** EasyOCR + Qwen2.5 (1.5B, 3B y 7B en 4 bits) y Qwen3-VL (2B y 4B). Los LLM de texto reciben `INSTRUCCIONES` cambiando «de esta foto» por «de este texto», y cada línea del OCR con su caja de 0 a 1000, para que puedan devolver la caja del plato. Así lo único que cambia entre lectores es lo que ve el modelo: el texto suelto o la página. Qwen2.5-1.5B y 3B van en float16 como en el 07/12; el 7B en 4 bits porque en float16 no cabe en la T4.
2. **Un modelo cada vez.** Cada lector se carga, lee las dos cartas y se libera (`gc` y `empty_cache`), también si falla. EasyOCR lee cada carta una sola vez, antes de los LLM, y su tiempo de carga y de lectura se suma al de cada lector con OCR. `generate` lleva `max_time` para que ningún lector cuelgue el cuaderno: si se corta, `platos_de_la_respuesta` se queda con los platos completos y la tabla lo dice.
3. **Las mismas reglas que Unlost.** Las respuestas pasan por `platos_de_la_respuesta` y `pintar` sin tocarlos. El cambio de moneda es el fijo de `cambio.py`, para que la medida no dependa de la red.
4. **Medidas.** Con la carta preparada, para Lucía y para Tom: platos leídos de 7 (un plato leído casa con el esperado por su nombre sin número, tildes ni mayúsculas, con `difflib` a 0,8 o más), colores bien de 7 (los de `ejemplos/carta.json`), verdes falsos (verde cuando lo esperado es rojo o gris, el error que puede hacer daño) y precios bien de 7 (los de `scripts/hacer_carta_preparada.py`). Por lector: segundos de carga, segundos de lectura por carta y memoria máxima de GPU. Con Rione 13, sin verdad de referencia: platos leídos, cuántos con precio y la foto marcada para verla a ojo.
5. **El código del cuaderno sale del repo.** El generador mete en el cuaderno `perfil.py`, `cambio.py`, `carta.py`, `lectura_carta.py` e `imagen.py` tal cual y `scripts/comparar_lectura.py`, sin sus imports internos, igual que `exportar_notebook.py`. Lo que se mide es el código que se entrega.

## Riesgos

- Sin cupo de GPU en Colab no se puede ejecutar. El cuaderno de entrega vale sin esta comparación.
- Con `max_time` el 4B puede quedarse corto en Rione 13. Se ve en la columna «cortada» y se cuenta como límite.
