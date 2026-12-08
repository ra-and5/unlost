# Design

## Context

Ver proposal.md, «Why». `atender(audio, perfil, imagen=None)` recibe la ruta de la foto, el clasificador elige `control` (cambio `control-en-vez-de-preparar`) y hoy solo contesta «Vale, miro tu bandeja.». Las salidas van a `salidas/<nombre del audio>` y cada modelo va detrás de una función pequeña para probar la lógica sin GPU. La carta (`f1-carta`, PR #1) añade `imagen.py` para pintar recuadros y el patrón `ver_carta` que llama `atender`. El control sigue el mismo patrón.

## Goals / Non-Goals

**Goals:**
- Que cada criterio de la historia tenga su test con modelos de mentira, sin GPU.
- Que cada estado (verde, rojo, gris) se pueda explicar en la defensa con una puntuación y un umbral.
- Código corto: un archivo para OWLv2 y otro para la lógica.

**Non-Goals:**
- Tocar el clasificador, el umbral o el modelo de la base.
- Un segundo modelo si OWLv2 por imagen basta (DINOv2 queda como plan B, supuesto 3).

## Decisions

1. **Dos archivos nuevos.** `owl.py` con `detectar(imagen, textos)` (OWLv2 por texto) y `buscar(imagen, recorte)` (OWLv2 por imagen), que devuelven puntuaciones y cajas en píxeles. Los usará también la cinta. `control.py` con la lógica en código puro (emparejar, decidir el estado, objetos de más, avisos y mensajes en `es` y `en`). Descartado un solo archivo, porque la cinta necesita OWLv2 sin la lógica del control.
2. **Antes o después, por si hay una bandeja guardada (supuesto 4).** Al guardar, se escribe `salidas/bandeja.json` con la ruta de la foto de antes y la caja y el nombre de cada objeto. Si existe, la petición es «después»: se compara y se borra. Descartado pasar las dos fotos en una petición, porque las gafas ven una cosa cada vez.
3. **OWLv2 por imagen para emparejar (supuesto 2).** Cada objeto de antes se recorta y se busca en la foto de después. Se usa la puntuación sin reescalar (sigmoide de los logits), porque `post_process_image_guided_detection` reescala y la mejor caja sale siempre con 1. Descartado CLIP para emparejar, porque es la pieza de la cinta. Plan B, DINOv2 sobre los recortes detectados por texto.
4. **Tres estados con dos umbrales (supuesto 3).** Verde si la puntuación llega a `UMBRAL_ESTA`, rojo si queda por debajo de `UMBRAL_FALTA`, gris en medio. Los dos se fijan con las fotos de la prueba en Colab y se apuntan en `decisiones.md`.
5. **Objetos de más.** En la foto de después también se detecta por texto. Lo que no se solapa (IoU < 0,3) con ninguna caja emparejada es «algo que no estaba en tu bandeja», con su nombre.
6. **Avisos antes de pasar.** Si antes aparece «a laptop» o «a water bottle», se añade una frase fija por idioma. Es general, no la normativa de cada aeropuerto.
7. **La respuesta la escribe el código.** Frases fijas por idioma, como en la base: la lista de objetos, «Lo tienes todo», «Te falta la cartera», «Comprueba las llaves», «Hay algo que no estaba…».
8. **`atender` llama al control.** Si la elección es `control` y hay imagen, `ver_bandeja(audio, imagen, perfil, modelos, carpeta)` devuelve el texto, la ruta de la foto marcada y lo que va al registro. Sin imagen, pide ver la bandeja. Los modelos de OWLv2 llegan como argumentos para los tests.
9. **La foto marcada es la de antes.** Es la que tiene todos los objetos, así se ve en rojo lo que falta. Se pinta con `imagen.py` de la carta cuando esté en `main`.
10. **El registro gana un bloque `control`.** Momento (antes o después), objetos con su nombre, puntuación y estado, objetos de más, avisos y umbrales.

## Risks / Trade-offs

- [OWLv2 no ve objetos pequeños o tapados] → la lista de nombres se ajusta en Colab y se usa `owlv2-large` si hace falta. Lo que no detecta antes no se puede comprobar después, y se cuenta como límite.
- [Dos objetos casi iguales (dos móviles negros)] → pueden salir los dos verdes. Se prueba en Colab y, si falla, gris.
- [Dos bandejas seguidas sin recoger la primera] → la segunda se tomaría como «después». Queda como límite (fuera de alcance).
- [`imagen.py` vive en `f1-carta`] → se une la carta a `main` antes de la tarea 4.1, o se rebasa esta rama.

## Supuestos

1. La lista de objetos es la de la propuesta, en inglés, porque OWLv2 se entrenó con texto en inglés. Se ajusta con las fotos.
2. OWLv2 por imagen separa un objeto que está de uno que falta en la misma bandeja.
3. Dos umbrales fijos bastan para separar verde, gris y rojo.
4. Basta un archivo `salidas/bandeja.json` para recordar la bandeja entre las dos peticiones.
5. Las fotos de la demo se hacen con una bandeja o caja en casa con móvil, cartera, llaves, reloj y auriculares.
