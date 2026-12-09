# Design

## Context

Ver proposal.md, «Why». `atender(audio, perfil, imagen=None)` recibe la ruta de la foto, el clasificador elige `control` (cambio `control-en-vez-de-preparar`) y hoy solo contesta «Vale, miro tu bandeja.». Las salidas van a `salidas/<nombre del audio>` y cada modelo va detrás de una función pequeña para probar la lógica sin GPU. La carta (`f1-carta`, PR #1) añade `imagen.py` para pintar recuadros y el patrón `ver_carta` que llama `atender`. El control sigue el mismo patrón.

## Goals / Non-Goals

**Goals:**
- Que cada criterio de la historia tenga su test con modelos de mentira, sin GPU.
- Que cada estado (verde, rojo, gris) se pueda explicar en la defensa con una puntuación y un umbral.
- Código corto y fácil de seguir: un archivo por modelo y otro para la lógica.

**Non-Goals:**
- Tocar el clasificador, el umbral o el modelo de la base.
- Entrenar o ajustar ningún modelo. Los tres se usan tal cual.

## Decisions

1. **Tres archivos nuevos, cada modelo para una cosa.** `owl.py`: OWLv2 dice *dónde* hay objetos (`detectar`) y `limpiar` deja una caja por objeto. `vectores.py`: CLIP dice *qué* es cada objeto y DINOv2 da un vector de cada uno para saber si dos fotos son *el mismo* objeto. `control.py`: la lógica en código puro (emparejar, decidir el estado, objetos de más, avisos y mensajes en `es` y `en`). La cinta usará `owl.py` y `vectores.py` sin la lógica del control. Descartado un solo archivo por eso mismo.
2. **Antes o después, por si hay una bandeja guardada (supuesto 4).** Al guardar, se escribe `salidas/bandeja.json` con la ruta de la foto de antes y el nombre, la caja y el vector de DINOv2 de cada objeto (así no hay que volver a pasar la foto de antes por el modelo). Si existe, la petición es «después»: se compara y se borra. Descartado pasar las dos fotos en una petición, porque las gafas ven una cosa cada vez.
3. **DINOv2 para emparejar (supuesto 2).** OWLv2 detecta los objetos en las dos fotos, se recorta cada uno y DINOv2 da un vector de cada recorte. Cada objeto de antes se empareja con el de después que más se parece, y cada objeto de después solo puede ser pareja de uno (así, si había dos móviles y vuelve uno, el otro falta). Se emparejan primero las parejas más parecidas. Descartado OWLv2 por imagen: en la prueba del 09/12 daba casi 1 a las llaves también cuando no estaban, porque siempre encuentra algo parecido. Descartado CLIP para emparejar: separaba peor (0,75 frente a 0,81).

   **CLIP para el nombre.** OWLv2 se equivoca de nombre (llamó «headphones» al cinturón), así que el nombre lo pone CLIP eligiendo entre una lista de nombres descriptivos («a bunch of keys», «a rolled-up belt»). Con nombres cortos («keys», «a belt») confundía un trozo del llavero con el cinturón.
4. **Tres estados con dos umbrales (supuesto 3).** Verde si el parecido llega a `UMBRAL_ESTA` (0,45), rojo si queda por debajo de `UMBRAL_FALTA` (0,35) y gris en medio. Salen de la prueba del 09/12: lo que estaba dio de 0,48 a 0,98 y lo que faltaba de 0,18 a 0,27. Se apuntan en `decisiones.md`.

   **Un objeto puede salir en varias cajas.** El llavero salió en tres (llaves, anilla y mando). Al decirlo por voz se agrupan por nombre y se dice una vez («te faltan las llaves»), pero en la foto se pintan todas. Si un trozo rojo está metido más de 0,3 en un objeto verde (en la foto de antes), pasa a gris: es un trozo que OWLv2 no volvió a cortar igual. Con las fotos a 1.600 px un trozo del mando dio 0,26 con todo en la bandeja y estaba metido 0,32 en el otro trozo; cuando faltaban las llaves, sus trozos tocaban como mucho 0,17 al cinturón. Si se equivoca, dice «compruébalo», nunca «lo tienes todo».

   **La foto se endereza al abrirla.** El móvil guarda el giro aparte (EXIF) y sin enderezarla salía tumbada.
5. **Objetos de más.** Un objeto de después es nuevo si no se parece al menos `UMBRAL_FALTA` a ningún objeto de antes **y** no está metido (solape de más de 0,3) en un objeto de después que sí se parece a uno de antes. Se avisa con su nombre («hay algo que no estaba en tu bandeja»). Hacen falta las dos reglas porque OWLv2 saca trozos sueltos y no corta igual las dos fotos. En la prueba del 09/12, con todo en la bandeja, salían tres falsos avisos: un trozo del llavero que se parecía 0,40 a uno de antes (lo para la primera regla) y el borde de las llaves y la clavija de los auriculares, que no se parecían a nada pero estaban dentro de objetos reconocidos (solape 0,46 y 0,44; los para la segunda).
6. **Avisos antes de pasar.** Si antes aparece una botella, se añade una frase fija por idioma sobre líquidos y portátil. Es general, no la normativa de cada aeropuerto. El portátil no se detecta: ocupa más de un cuarto de la foto y `limpiar` lo quita, y CLIP llamaba «portátil» al móvil.
7. **La respuesta la escribe el código.** Frases fijas por idioma, como en la base: la lista de objetos, «Lo tienes todo», «Te falta la cartera», «Comprueba el reloj», «Hay algo que no estaba…». Los objetos se agrupan por nombre y cada nombre se dice una vez con el peor estado de sus objetos: si de dos móviles falta uno, «Te falta el móvil»; si el llavero sale en tres trozos, se nombra una vez.
8. **`atender` llama al control.** Si la elección es `control` y hay imagen, `ver_bandeja(audio, imagen, perfil, modelos, carpeta)` devuelve el texto, la ruta de la foto marcada y lo que va al registro. Sin imagen, pide ver la bandeja. Sin objetos en la foto, lo dice y no guarda ni borra nada. OWLv2, CLIP y DINOv2 van juntos en `objetos_de_la_foto` y llegan como argumento (`ModelosControl`) para los tests.
9. **La foto marcada.** Antes del escáner, cada objeto en amarillo con su nombre (aún no se sabe si volverá). Después, la foto de antes, que tiene todos los objetos, con cada uno en verde, gris o rojo; así se ve en rojo lo que falta. Se pinta con `imagen.py`. Primero se guarda una copia derecha de la foto en `salidas/`, porque el móvil guarda el giro aparte (EXIF) y las cajas no coincidirían.
10. **El registro gana un bloque `control`.** Momento (antes o después), objetos con su nombre, puntuación y estado, objetos de más, avisos y umbrales.

## Risks / Trade-offs

- [OWLv2 no ve objetos pequeños o tapados] → la lista de nombres se ajusta en Colab y se usa `owlv2-large` si hace falta. Lo que no detecta antes no se puede comprobar después, y se cuenta como límite.
- [El margen por arriba es pequeño] → lo que estaba dio 0,48 como mínimo y el umbral es 0,45. Si con otras fotos algo que está sale gris, se baja el umbral; mejor gris («compruébalo») que rojo por error.
- [Tres modelos en Colab] → OWLv2, CLIP y DINOv2 pequeño caben de sobra en la T4 junto a Qwen, y cada uno se carga solo la primera vez que hace falta.
- [Dos objetos casi iguales (dos móviles negros)] → el emparejamiento uno a uno hace que, si vuelve uno, el otro falte. Lo que no se puede saber es *cuál* de los dos ha vuelto. Falta probarlo con fotos de verdad.
- [Dos bandejas seguidas sin recoger la primera] → la segunda se tomaría como «después». Queda como límite (fuera de alcance).

## Supuestos

1. La lista de objetos es la de la propuesta, en inglés, porque OWLv2 y CLIP se entrenaron con texto en inglés. **Comprobado el 09/12:** con la lista encontró los 6 objetos de la bandeja.
2. ~~OWLv2 por imagen separa un objeto que está de uno que falta.~~ **No se cumplió el 09/12** (las llaves daban casi 1 sin estar). Se cambia por: DINOv2 sobre los recortes de OWLv2 separa un objeto que está de uno que falta. **Comprobado el 09/12:** está de 0,48 a 0,98 y falta de 0,18 a 0,27.
3. Dos umbrales fijos bastan para separar verde, gris y rojo. **Comprobado el 09/12** con una bandeja; falta probar con más fotos.
4. Basta un archivo `salidas/bandeja.json` para recordar la bandeja entre las dos peticiones.
5. Las fotos de la demo se hacen con una bandeja o caja en casa con móvil, cartera, llaves, reloj y auriculares.
