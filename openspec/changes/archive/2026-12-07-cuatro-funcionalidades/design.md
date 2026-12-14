# Design

## Context

La base está archivada (`openspec/specs/`) y probada en Colab con carta, timo y maleta. Ver proposal.md, «Why». El clasificador puntúa cada opción con las log-probabilidades del LLM sobre la palabra de la opción, así que el nombre de cada opción es también lo que el LLM tiene que «decir».

## Goals / Non-Goals

**Goals:**
- Que las dos ramas (`f1-carta` y las de las otras funcionalidades) partan de una base con las cuatro opciones, la imagen ya recibida y las salidas sin pisarse.
- Cambiar lo justo. Misma lógica de umbral y de duda, mismos tests con otros nombres.

**Non-Goals:**
- Tocar el umbral o el modelo. La forma de puntuar sí cambió después de la prueba en Colab (decisión 7).
- Leer la imagen o el vídeo.

## Decisions

1. **Opciones `carta`, `cinta`, `preparar` y `album`.** Una palabra corta y distinta por opción, porque el LLM puntúa esa palabra. `preparar` en vez de `maleta`, para que la palabra «maleta» de la frase no empuje hacia una de las dos. `album` sin tilde, como identificador. Descartado `hacer_maleta` (vuelve a llevar «maleta» y son más tokens).
2. **La pregunta al LLM separa cinta y preparar por la situación.** Cinta: está en el aeropuerto esperando su equipaje y quiere saber si ya sale. Preparar: está haciendo la maleta o la mochila antes del viaje y quiere saber qué le falta o qué no puede llevar. Descartado separar por palabras clave (no generaliza).
3. **`atender(audio, perfil, imagen=None, ...)`.** Un solo argumento con la ruta de una foto o de un vídeo. La base no lo abre, solo lo apunta en el registro. Cada funcionalidad decide cómo leerlo. Descartados un argumento para foto y otro para vídeo (la base no necesita saber cuál es) y pasar la imagen ya cargada (obliga a la base a elegir una librería).
4. **Salidas en `salidas/<nombre del audio>.mp3`.** `atender` calcula la ruta a partir del audio de entrada y se la pasa a `hablar`. La carpeta se crea si no existe y va al `.gitignore`, porque se genera en Colab. La imagen marcada de cada funcionalidad seguirá la misma regla (`salidas/<nombre>.jpg`). Descartado un contador o la fecha en el nombre (no se sabe qué salida es de qué ejemplo).
5. **El registro guarda `imagen` y `audio_respuesta`.** Así cada línea dice de qué foto salió y dónde está su respuesta.
6. **`ejemplos.json` admite un campo `imagen` opcional.** Los ejemplos de la base no lo llevan. Cada funcionalidad añadirá los suyos con su foto o su vídeo.
7. **Puntuar solo el primer token de cada opción (06/12, tras la prueba en Colab).** La base sumaba la log-probabilidad de todos los tokens de la opción. Con el tokenizador de Qwen2.5-1.5B-Instruct, `album` es un token, `carta`, `cinta` y `ninguna` son dos y `preparar` son tres. En la primera prueba en Colab salieron 6 de 9 criterios y 1 de 5 a ciegas, con preparar y ninguna por debajo («Preparar la maleta» dio carta 0,61), y la hipótesis fue que la suma castigaba a las opciones largas. La segunda vuelta la desmintió, porque sumando y con el primer token salieron las mismas seguridades. Se mantiene el primer token porque es más simple, ya que hace falta una sola pasada del modelo en vez de una por opción. Los primeros tokens de las cinco opciones son distintos (`cart`, `c`, `pre`, `album`, `ning`), así que el primero basta para distinguirlas, y el código lo comprueba. Descartados la media por token (sigue dependiendo de cómo se parte cada palabra) y cambiar los nombres de las opciones (ya están en los mensajes, los tests y los ejemplos).
8. **Ejemplos resueltos en la pregunta al LLM (few-shot, 06/12).** `PREGUNTA` lleva diez frases ya resueltas, dos por opción, una en español y otra en inglés, sacadas de `EJEMPLOS_PREGUNTA`. Marcan las dos fronteras que fallaban en Colab. Cinta y preparar hablan las dos de la maleta y solo cambia la situación («Estoy en el aeropuerto y todavía no veo mi maleta» frente a «Estoy haciendo la maleta para Londres, ¿se me olvida algo?»). Ninguna y carta hablan las dos de comer y solo cambia si hay una carta delante («¿Dónde puedo cenar cerca del hotel?» frente a «¿Cuál de estos platos no lleva lactosa?»). Ninguna frase coincide con las de la demo ni con las de la prueba a ciegas, y un test lo comprueba, para no darle al LLM la respuesta de lo que se evalúa. Las descripciones de cada opción no cambian, para que la próxima vuelta en Colab mida solo el efecto de los ejemplos. Descartados más ejemplos (alargan la pregunta y el modelo pequeño se puede perder) y reescribir las descripciones a la vez (no se sabría cuál de los dos cambios ayudó).

## Risks / Trade-offs

- [El LLM confunde cinta y preparar con frases que hablan de la maleta] → es el criterio 6. **Límite conocido, aceptado por el autor tras la tercera vuelta en Colab.** «Mira mi maleta» da cinta con 1,00 en vez de duda. Un LLM pequeño puede equivocarse con mucha seguridad, y por eso Unlost tiene umbral, duda y registro. El umbral solo frena los errores con poca seguridad, así que este pasa, pero queda en el registro con sus números. Se arreglaría mirando la foto, que distingue el aeropuerto de la cama, y eso va en las ramas de cada funcionalidad. Posible causa, sin comprobar, el ejemplo resuelto «I'm at baggage claim, can you spot my bag?», que pide mirar una maleta y es cinta. No se prueba Qwen2.5-3B ni se tocan los ejemplos para que pase c6, porque sería ajustar la pregunta al caso que se evalúa.
- [Las cinco opciones reparten la probabilidad y los aciertos bajan del umbral 0,7] → se mira en la prueba de Colab. Si pasa, se ajusta el umbral en otro cambio, con los datos.
- [El primer token de cinta es `c`, una sola letra muy corriente, y puede llevarse probabilidad de otras palabras que empiezan igual] → se mira en la segunda prueba de Colab, sobre todo con «Mira mi maleta» y las frases de preparar.
- [Las frases que no son para Unlost no llegan a ninguna] → en la tercera vuelta, libre_2 («Me están choriendo») dio carta 0,52, cinta 0,36 y ninguna 0,00, y libre_4 («¿Eres del Barça o del Madrid?») dio preparar 0,62 y ninguna 0,04. Las dos salen duda en vez de ninguna. No actúa por su cuenta, pregunta, que es el fallo seguro. Se deja así.
- [Los audios del timo dejan de tener sentido] → `c2_*` se quitan de la demo. «Me están choriendo» (libre_2) se queda en la prueba a ciegas esperando ninguna.

## Migration Plan

Se hace en `main`, con los tests en verde en cada commit. Después se regenera el notebook y cada uno abre su rama desde `main`.

## Supuestos (validados por el autor el 06/12)

1. Las frases de los criterios nuevos son «¿ya sale mi maleta?» (2, cinta), «hazme el diario del viaje» (10, álbum) y «mira mi maleta» (6, duda entre cinta y preparar). Salen del README, cambiadas para que se entiendan sin la foto.
2. El criterio 3 se queda con «preparar la mochila» y «preparar la maleta», y el 7 («¿Me falta algo para el viaje a Roma?») pasa a esperar `preparar`.
3. Los audios `c2_me_estan_timando.wav` y `c2_pagando_de_mas.wav` se borran del repo. Los vuelve a grabar el autor como `c2_ya_sale_mi_maleta.wav`, `c6_mira_mi_maleta.wav` y `c10_diario_del_viaje.wav`. `c6_merece_la_pena.wav` se borra.
4. libre_2 («Me están choriendo») pasa a esperar `ninguna` y libre_3 pasa de `maleta` a `preparar`.
5. El álbum es el criterio 10, para no renumerar los criterios 7, 8 y 9 de la base.
6. La cuarta funcionalidad es la cinta. Si al final no lo es, solo cambia la opción `cinta` y sus frases.
