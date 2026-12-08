# Design

## Context

Ver proposal.md, «Why». `atender(audio, perfil, imagen=None)` recibe la ruta del vídeo y el clasificador ya elige `cinta`. `owl.py`, del control (`f2-control`), tiene `detectar(imagen, textos)`. La carta añade `imagen.py` para pintar recuadros. El límite conocido c6 («Mira mi maleta» sale cinta con 1,00) no se arregla aquí: sigue eligiéndose por la frase.

## Goals / Non-Goals

**Goals:**
- Que cada criterio de la historia tenga su test con modelos de mentira, sin GPU ni vídeos.
- Que el aviso se pueda explicar con una puntuación, un umbral y un número de fotogramas seguidos.
- Que el vídeo de la demo se analice en la T4 en menos de un minuto.

**Non-Goals:**
- Un tracker de objetos.
- Cambiar el clasificador.

## Decisions

1. **Un archivo nuevo, `cinta.py`.** Lee los fotogramas, pide a OWLv2 las maletas, pide a CLIP los parecidos y decide. CLIP va detrás de dos funciones pequeñas (`vector_de_imagenes` y `vector_de_texto`) para los tests. Descartado otro archivo para CLIP: solo lo usa la cinta.
2. **Unos pocos fotogramas por segundo (supuesto 4).** Se analiza uno de cada `CADA` fotogramas (3 por segundo con 30 fps). OWLv2 tarda en la T4 y una maleta tarda varios segundos en pasar.
3. **Las maletas, con OWLv2 por texto.** `detectar(fotograma, ["a suitcase", "luggage"])`. Descartado YOLO (clase `suitcase` de COCO): el profesor pidió un modelo distinto del que dan, y OWLv2 ya está en el proyecto.
4. **El parecido, con CLIP (supuestos 2 y 3).** Coseno entre cada recorte y la descripción («a photo of» + descripción) y entre cada recorte y la foto. Si el perfil tiene las dos, cuenta la mayor. Plan B para foto con foto: DINOv2, mejor para reconocer la misma cosa. CLIP se queda para el texto.
5. **Tres estados con dos umbrales.** Verde si el parecido llega a `UMBRAL_TUYA`, amarillo si llega a `UMBRAL_PARECIDA`. Se fijan con la prueba en Colab y se apuntan en `decisiones.md`.
6. **Varios fotogramas seguidos (supuesto 5).** Solo es la tuya si sale verde en `SEGUIDOS` fotogramas analizados seguidos (3 al empezar). El segundo que se dice es el del primero de ellos.
7. **La respuesta la escribe el código.** Frases fijas por idioma, como en la base y en el control.
8. **Salidas: el vídeo marcado y el mejor fotograma.** El vídeo lleva recuadros en los fotogramas analizados (verde la tuya, amarillo las parecidas), y el mejor fotograma va aparte como foto para el notebook.
9. **`atender` llama a la cinta.** Si la elección es `cinta` y hay vídeo, `ver_cinta(audio, video, perfil, modelos, carpeta)` devuelve el texto, las rutas de salida y lo que va al registro. Sin vídeo, pide ver la cinta.
10. **El perfil gana `foto_maleta` y `maleta`** (ruta y descripción, las dos opcionales). Lucía tiene las dos y Tom solo la descripción en inglés.

## Risks / Trade-offs

- [CLIP se fija en «qué es» y no en «cuál es»] → con muchas maletas negras puede fallar. Se prueba en Colab y, si falla con la foto, DINOv2.
- [Fotogramas movidos o maletas tapadas] → la regla de varios seguidos evita avisos falsos, y el registro apunta los fotogramas.
- [`owl.py` y `imagen.py` viven en otras ramas] → se une el control y la carta a `main` antes de las tareas que los usan, o se rebasa esta rama.

## Supuestos

1. OWLv2 encuentra las maletas de un vídeo grabado con el móvil con «a suitcase» y «luggage».
2. CLIP con la descripción pone la tuya por encima de las demás.
3. CLIP con la foto pone la tuya por encima de las demás. Si no, DINOv2.
4. Tres fotogramas por segundo bastan y el vídeo de la demo se analiza en menos de un minuto en la T4.
5. Tres fotogramas seguidos evitan las falsas alarmas sin perder la tuya.
6. Los vídeos de la demo se graban en casa con 4 o 5 maletas en fila, porque no hay una cinta de verdad.
