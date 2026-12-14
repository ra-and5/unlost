# Design

## Context

- La moneda de la carta la decide `MONEDAS` en `unlost/lectura_carta.py`, que hoy solo conoce € £ $ ¥ CHF, y el ¥ es siempre JPY. Lo que no está en la tabla deja la moneda vacía y no se convierte («no sé en qué moneda está el precio»).
- `unlost/cambio.py` pide el cambio a Frankfurter, que da CNY (comprobado el 14/12: 1 CNY = 0,13895 € = 0,11608 £). La tabla fija `CAMBIO_FIJO` tiene una sola fecha (`FECHA_FIJO`) para todas las monedas y no tiene CNY.
- `IDIOMAS_CARTA`, `PREGUNTAS_CAMARERO` y `COCINAS` (en `unlost/carta.py`) no tienen `zh`. La pregunta al camarero cae al inglés y `tipicos_de` no pregunta nada.
- El color de una alergia solo sale de los números 1-14 del reglamento. Una carta sin números da gris, que es lo que se quiere enseñar con la carta real.
- Los cuadernos los genera `scripts/exportar_notebook.py` con las piezas de `scripts/partes/`. Los ejemplos y lo esperado de la carta están en `ejemplos/carta.json`.

## Goals / Non-Goals

**Goals:**
- Que una carta en chino con yuanes recorra el mismo pipeline que la italiana, con los mismos dos perfiles y los mismos audios.
- Un cuaderno aparte que se pueda ejecutar en Colab sin tocar los demás.

**Non-Goals:**
- Cambiar cómo se decide el color, el clasificador o Whisper.
- Meter el chino en el cuaderno de entrega antes de verlo funcionar en Colab.

## Decisions

1. **El ¥ depende del idioma de la carta.** El símbolo es el mismo para el yuan y el yen. Se decide con el idioma que devuelve el mismo modelo: `zh` → CNY, cualquier otro → JPY. Alternativa descartada: preguntarle al modelo el código ISO, porque el prompt ya pide «el símbolo o el código» y añadir otra regla para el modelo es menos explicable que una línea de código.
2. **La tabla fija se renueva entera el día que entra el yuan.** `CAMBIO_FIJO` tiene una sola fecha, así que se vuelven a pedir a Frankfurter todas sus monedas más CNY el mismo día y se cambia `FECHA_FIJO`. Alternativa descartada: una fecha por moneda, que complica el registro para una moneda más.
3. **Las preguntas al camarero en chino son fijas, como las demás.** «这道菜含有麸质吗？», «这道菜含有坚果吗？» y «这道菜是素食吗？». Son de salud, así que no las escribe un modelo. Detrás va la misma pregunta en el idioma del perfil, de la misma tabla, entre paréntesis: el turista no lee chino y tiene que saber qué enseña. Vale para todas las cartas («Questo piatto contiene glutine? (¿Este plato lleva gluten?)»). Alternativa descartada: un audio de la pregunta para el camarero, que es una salida más por cada plato gris.
4. **La carta preparada en chino lleva una glosa en inglés debajo de cada plato.** Muchas cartas de China para turistas son así, y SD 3.5 sin T5 no entiende el chino: la glosa va en la descripción, que es lo que se le pasa al modelo de difusión junto al nombre. El nombre del plato, que es lo que dice la voz, sigue en chino.
5. **Los platos de la carta preparada** (precios pensados para que el cambio decida el amarillo):

   | N.º | Plato | Precio | Alérgenos | Lucía | Tom |
   |---|---|---|---|---|---|
   | 1 | 素炒时蔬 (Stir-fried seasonal greens) · 素 | 38 元 | 6 | 🟢 | 🟢 |
   | 2 | 蒜蓉西兰花 (Garlic broccoli) · 素 | 32 元 | 11 | 🟢 | 🟢 |
   | 3 | 杏仁豆腐 (Almond tofu) · 素 | 28 元 | 7, 8 | 🟢 | 🔴 |
   | 4 | 松茸菌汤 (Matsutake soup) · 素 | 128 元 | 9 | 🟡 (≈ 17,8 €) | 🟡 (≈ 14,9 £) |
   | 5 | 小笼包 (猪肉 · Pork soup dumplings) | 34 元 | 1, 3, 6 | 🔴 | 🟢 |
   | 6 | 北京烤鸭 (鸭 · Peking duck) | 168 元 | 1, 6 | 🔴 | 🟡 (≈ 19,5 £) |
   | 7 | 腰果虾仁 (虾仁 · Cashew shrimp) | 88 元 | 2, 8 | 🔴 | 🔴 |
   | 8 | 担担面 (Dan dan noodles) | 36 元 | — | ⚪ | ⚪ |

   Lucía tiene 15 € por plato (unos 108 元) y Tom 12 £ (unos 103 元). Los precios verdes y los rojos quedan lejos de esos límites para que un cambio distinto no los mueva.
6. **La carta real es la de Deshixuan entera**, con el cartel impreso de 15 platos y la pizarra escrita a mano, reducida a 2000 px de lado largo. Es lo que vería el viajero. Sus precios impresos no llevan 元 («48/例»), así que puede quedarse sin moneda: también es un resultado.
7. **El cuaderno aparte es una pieza más de `scripts/partes/`** (`otro_alfabeto.py`) que el script escribe en `cuadernos/carta-otro-alfabeto.ipynb`, pero que no está en `PIEZAS`, así que no entra en la entrega. Lo esperado de cada carta va en `ejemplos/carta.json`, en una clave nueva, y las métricas reutilizan las de la carta.

## Risks / Trade-offs

- Qwen3-VL-4B puede leer mal los caracteres, partir la glosa como otro plato o no copiar los números de alérgenos. La celda de colores frente a lo esperado lo enseña, y si pasa se apunta como límite.
- El clasificador y Whisper no cambian, pero `tipicos_de` con la cocina china cambia el orden de los verdes, así que «El 1» puede ser otro plato verde que el más barato. Lo que se comprueba es que el plato dibujado sea un verde de la lista.
- Un ¥ en una carta en japonés o en otra lengua sigue siendo yen; si el modelo da mal el idioma, la moneda sale mal. Queda en el registro.
- La foto de Deshixuan es CC0 (Wikimedia Commons, autor Lau Hau Yatyue Tiger). Se cita igualmente en la guía.

## Supuestos para revisar

1. Basta con el chino; el coreano queda fuera aunque costaría poco.
2. La glosa en inglés en la carta preparada está bien, porque sin ella SD 3.5 no sabe qué dibujar.
3. Renovar entera la tabla fija del cambio con la fecha del día en que entra el yuan.
4. «El 1» y «The second one» se aceptan si dibujan un verde de su lista, sin fijar cuál.
5. La carta de Deshixuan entera, con la pizarra a mano, y no solo el cartel impreso.
6. Los ocho platos y precios de la tabla de la decisión 5.
7. La traducción de la pregunta al camarero cambia también lo que se ve con las cartas italianas, en la tarjeta y en el registro.
