# Proposal

## Why

Como viajero que pasa el control de seguridad con prisa y con la bandeja llena de cosas pequeñas, quiero que las gafas miren la bandeja al dejarla y al recogerla, para no irme sin la cartera, las llaves o los auriculares.

Hoy, cuando el clasificador elige `control`, Unlost contesta «Vale, miro tu bandeja.» y ahí se para. Es la funcionalidad que propuso el profesor en la S2 («lo que entra en la bandeja, sale»), con un detector específico y no el YOLO del notebook, que no conoce una cartera ni un cargador. Lo que decide no es detectar, sino comparar la bandeja antes y después objeto a objeto.

## What Changes

- **Antes del escáner.** Con la foto de la bandeja, OWLv2 busca por texto los objetos de una lista (móvil, cartera, llaves, reloj, cinturón, portátil, auriculares, cargador, gafas, pasaporte, monedas, botella) y CLIP pone nombre a cada uno. Unlost los nombra por voz y guarda la bandeja.
- Si ve un portátil o una botella, avisa de que en muchos aeropuertos el portátil va aparte y los líquidos en bolsa.
- **Al salir del escáner.** Con la foto nueva, OWLv2 vuelve a buscar los objetos y DINOv2 compara cada objeto de antes con los de después. El código decide con dos umbrales si está (verde), si falta (rojo) o si no está claro (gris, «comprueba las llaves»).
- Lo que aparece después y no estaba antes se avisa («hay algo que no estaba en tu bandeja»).
- Si no hay bandeja guardada, pide verla antes de pasarla. Si la foto no deja ver ningún objeto, lo dice y no se inventa nada.
- La foto de antes sale marcada con el color de cada objeto en `salidas/`, y el registro apunta cada objeto con su estado y su puntuación.
- OWLv2 va en un archivo propio y CLIP y DINOv2 en otro, porque la cinta también los usa.

## Capabilities

### New Capabilities

- `control`: guardar la bandeja antes del escáner, compararla al salir, decir qué falta, qué es dudoso y qué no estaba, y avisar de lo que no debería ir en la bandeja.

### Modified Capabilities

Ninguna. El registro ya admite datos de cada funcionalidad y la demo ya pasa la imagen de cada ejemplo.

## Fuera de alcance

- Más de una bandeja a la vez.
- Ver dentro de bolsas o mochilas (es el escáner de rayos X, no las gafas).
- La normativa de líquidos de cada aeropuerto. Se avisa de forma general.
- El vídeo, que va en la cinta.
- Elegir la funcionalidad mirando la foto. Se sigue eligiendo por la frase.

## Impact

- Código nuevo en `unlost/`: `owl.py` (OWLv2), `vectores.py` (CLIP y DINOv2) y `control.py` (la lógica), con sus tests con modelos de mentira.
- `unlost/asistente.py`: cuando elige `control`, llama al control en vez de contestar solo «Vale, miro tu bandeja.».
- Dependencias en Colab: `transformers` (ya está por Qwen) con `google/owlv2-base-patch16-ensemble`, `openai/clip-vit-base-patch32` y `facebook/dinov2-small`, y Pillow para pintar.
- `scripts/exportar_notebook.py` (orden de los archivos), `ejemplos/` (fotos de la bandeja y sus audios), README, `docs/guia.md` y `docs/decisiones.md`.
