# Proposal

## Why

Con fotos de cartas reales, EasyOCR y la tabla de frases se quedan cortos. Las columnas se mezclan, el precio que va una sola vez por sección no llega a cada plato, las letras pequeñas de la leyenda no se leen y el OCR pega a un plato palabras de otro (la parmigiana de Voglia di Pizza, no vegetariana por un «Pollo» de otra línea). El 09/12 decidimos que la carta la lea un modelo de visión que mira la foto entera, Qwen3-VL-4B-Instruct. En la prueba en local con Rione 13 sacó los 56 platos con todos los precios bien, y los alérgenos de 36 de 49 platos. Antes no se leía ninguno, porque la leyenda no salía.

Las reglas no cambian. El modelo copia lo que ve y el código decide el color, primero la salud y después el precio.

## What Changes

- **BREAKING** Qwen3-VL-4B-Instruct sustituye a EasyOCR, a la tabla de frases (`frases_carta.py`) y a la forma de juntar líneas en platos (`lectura_carta.py`). Mira la foto entera y devuelve JSON. Por cada plato da el nombre, el precio, los alérgenos tal como están escritos, la descripción, si es vegetariano (sí, no o no dice) con el ingrediente que lo decide, y su caja en la foto. Para la carta da el idioma y la moneda. Si el precio está una vez por sección, lo repite en cada plato.
- **BREAKING** Los números de alérgeno se traducen en el código con la tabla fija del Reglamento (UE) 1169/2011 (1 gluten … 14 moluscos). La leyenda que lea el modelo no se usa. Lo que no es un número del 1 al 14 se ignora (por ejemplo «4pz») y queda en el registro.
- Un plato sin alérgenos escritos sale gris para cualquier alergia, nunca verde.
- El modelo dice si un plato es vegetariano y nombra el ingrediente que lo decide. Si dice que no y ese ingrediente no está en el nombre ni en la descripción del plato, el código no se fía y el plato sale gris.
- La foto marcada usa la caja que da el modelo. Un plato sin caja válida sale en la voz y en el registro, pero no se pinta.
- Unlost termina siempre diciendo que lo confirme con el camarero.
- El modelo se carga solo cuando se pide la carta, en float16 (la T4 no tiene bfloat16), y se libera al acabar.
- **BREAKING** La carta preparada se rehace con la lista de números de cada plato y su leyenda, en lugar de frases como «senza glutine», y sus colores esperados cambian.
- La base sigue con Qwen2.5-1.5B para elegir la funcionalidad y decir qué platos son típicos.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `carta`: la carta la lee Qwen3-VL. Los alérgenos salen de los números con la tabla del reglamento, la dieta sale del modelo con su ingrediente, y la caja de la foto marcada también sale del modelo. Se quitan los requisitos de la leyenda leída de la foto y de la tabla de frases. Cambian la carta preparada y sus colores, el motivo de la foto que no vale y lo que guarda el registro de cada plato.

## Fuera de alcance

- Cambiar las reglas del color, el cambio de moneda, las preguntas para el camarero o cómo se escribe la recomendación.
- Cambiar el LLM de la base o el clasificador.
- Alérgenos escritos con palabras («contiene glutine»). Solo cuentan los números del reglamento.
- Usar la leyenda de la foto, también cuando una carta cambia el orden del reglamento (supuesto 2 del design).
- Más alergias o dietas en el perfil.
- Afinar Qwen3-VL o comparar otros modelos de visión.
- Arreglar en el código los fallos que salieron en local (La gialla sin el 8 y Napoli sin el 14). Se dejan como límite.

## Impact

- `unlost/lectura_carta.py` se reescribe para pedir el JSON a Qwen3-VL, leerlo y pasarlo a platos, con los números del reglamento, las cajas y la carga y descarga del modelo.
- `unlost/frases_carta.py` desaparece, con `tests/test_frases_carta.py` y `tests/datos_ocr.py`.
- `unlost/carta.py` añade el aviso del camarero y el gris de la dieta que no se puede comprobar. `color_del_plato` no cambia.
- `unlost/asistente.py`, en `ver_carta` y en el registro de la carta.
- `ejemplos/carta_preparada.png` rehecha con un script nuevo, `ejemplos/carta.json` con los colores nuevos y `scripts/exportar_notebook.py`. La instalación cambia `easyocr` por `transformers>=4.57` y `torchvision`. Se quitan la celda que comparaba Qwen2.5 y la que leía sin la tabla de frases, porque usan el OCR. Lo aprendido se queda como texto.
- `docs/decisiones.md`, README y `docs/guia.md`.
- Choca con `f2-donde` (PR #5) en `asistente.py`, en `exportar_notebook.py` y en la instalación. Se resuelve al traer `main` cuando ese PR esté unido.
