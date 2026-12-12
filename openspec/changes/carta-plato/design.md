# Design

## Context

Ver proposal.md, «Why». Hoy `ver_carta` lee la carta con Qwen3-VL, pinta cada plato con `carta.pintar`, escribe la voz con `carta.recomendacion` (los verdes, primero los típicos y después del más barato al más caro) y marca la foto con el precio de cada plato. Qwen3-VL se carga para cada carta y se libera al acabar.

La comparación del 12/12 (`cuadernos/comparar_plato.ipynb`, `docs/cuadricula.png`, `docs/resultados.json`) dio, por imagen de 512×512 en la T4: SD-Turbo 0,8 s, SDXL-Turbo 0,4 s y SD 3.5 Medium 15 s. SD 3.5 Medium es el único que reconoció los 7 platos sin pintar nada que la carta no dice. Con el T5 en 8 bits se quedó sin RAM tres veces y se ejecutó sin él.

## Goals / Non-Goals

**Goals:**
- Que cada criterio tenga su test con un modelo de mentira, sin GPU ni descargas.
- Que `plato.py` sea corto y se entienda entero: el modelo, la frase, el número y la pregunta pendiente.
- Tocar lo mínimo de la carta que ya funciona.

**Non-Goals:**
- Cambiar los colores, el orden de la recomendación o la lectura de la carta.
- Tocar el clasificador.

## Decisions

1. **SD 3.5 Medium sin T5, cargado solo para dibujar.** `StableDiffusion3Pipeline` con `text_encoder_3=None` y `tokenizer_3=None`, en float16 (la T4 no tiene bfloat16), en la GPU entera sin `enable_model_cpu_offload`. Ocupa 7,4 GB, que caben porque Qwen3-VL ya ha soltado la suya. 40 pasos, guía 4,5, 512×512 y semilla 0, los ajustes de la comparación, para que el mismo plato salga igual. Se libera al acabar, también si falla, como Qwen3-VL. Descartados SD-Turbo (pintó algo como marisco en el risotto vegetariano) y SDXL-Turbo (no reconoció los carciofi alla giudia).

2. **La frase es la de la comparación.** «{nombre}, {descripción}. Food photography of the dish served on a plate in a restaurant.», con los « · » de la descripción cambiados por comas. Sin descripción, solo el nombre. Es la que se probó, así que el resultado de la comparación vale para Unlost.

3. **El número es el orden de la voz.** `carta.py` gana `verdes_en_orden(platos, de_aqui)`, que es el orden que ya usaba `recomendacion` (típicos primero, después del más barato al más caro), y `recomendacion` lo usa. Así la voz, la foto y la pregunta pendiente no pueden tener números distintos. `recomendacion` recibe `numerar=False`: con `True` dice «el 1, Carciofi alla giudia» («number 1, …» en inglés). Por defecto no cambia nada, así que sus tests siguen igual. Para no preguntar dos veces al LLM qué platos son típicos, `ver_carta` lo pregunta una vez (`tipicos_de`) y se lo pasa a `recomendacion` (`de_aqui`).

4. **La pregunta pendiente es un archivo, como la bandeja del control.** `salidas/carta_pendiente.json` con el idioma del perfil y cada verde con su número, su nombre y su descripción. Se escribe al leer una carta con verdes y se borra al leer una sin verdes o al atender otra petición que no sea un número. Descartado guardarla en una variable: se perdería entre celdas del cuaderno y no se vería qué hay guardado.

5. **El número lo saca el código, antes de nada no.** `atender` sigue pasando la frase por el clasificador. Es una petición del plato si hay pregunta pendiente, `numero_dicho(oido)` encuentra un número y el clasificador no elige control ni donde, ni carta con una foto nueva (una carta nueva se lee). Así «Mira la bandeja, tengo 2 móviles» va al control. `numero_dicho` busca primero cifras («El 2.», «2º», «2nd») y después palabras («dos», «segundo», «two», «second»), del 1 al 10, sin tildes ni mayúsculas. «Un» y «una» no cuentan, porque son artículos. Descartada una opción nueva en el clasificador: «el 3» no significa nada sin la pregunta de antes, y el modelo de 1,5B ya junta maleta con control.

6. **La imagen dice que es orientativa.** Una franja abajo con «Imagen orientativa» (o «Illustrative image»), y la voz lo repite. La voz solo dice el nombre del plato, que es de la carta, y nunca ingredientes. Se guarda en `salidas/<audio>_plato_<número>.png`.

7. **`plato.py` aparte.** Tiene la frase, `numero_dicho`, guardar, leer y borrar la pregunta pendiente, `rotular` y `dibujar_con_sd35`. `ver_plato` va en `asistente.py`, al lado de `ver_carta`, y el modelo llega como argumento (`ModelosPlato`) para los tests.

8. **El registro.** La petición queda como `carta`, con el motivo «el viajero pidió ver el plato 2 de la carta anterior», y un bloque `plato` con el número, el nombre, la frase, el modelo, los segundos de carga y de dibujo, la imagen y el error.

## Risks / Trade-offs

- [Tarda] Unos 60 s en cargar y 15 s en dibujar cada vez, porque se libera al acabar. Solo se dibuja el plato que se pide.
- [Sin T5 entiende peor el texto] Los dos CLIP leen hasta 77 tokens y nuestras frases son más cortas. En la comparación, sin T5 ya fue el mejor de los tres.
- [El modelo se inventa cosas] Con 7 platos no se inventó nada, pero no está garantizado. Por eso es orientativa y no decide nada.
- [Un número que no es para el plato] «Por 15 euros» con una pregunta pendiente y sin foto contestaría que no hay plato 15. Queda como límite.
- [Licencia] SD 3.5 Medium pide aceptar su licencia en Hugging Face y el secreto `HF_TOKEN` en Colab.

## Supuestos

1. Whisper escribe el número como cifra o como palabra, y `numero_dicho` entiende las dos.
2. Los 7,4 GB de SD 3.5 Medium caben en la T4 con Whisper y Qwen2.5-1.5B cargados.
3. La frase de la comparación sirve también con platos de cartas reales.
