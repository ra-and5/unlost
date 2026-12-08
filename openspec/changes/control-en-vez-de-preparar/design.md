# Design

## Context

El cambio `cuatro-funcionalidades` (archivado el 07/12) dejó el clasificador con `carta`, `cinta`, `preparar` y `album`. Su supuesto 6 ya preveía que las funcionalidades de Nikolas podían cambiar «solo cambiando la opción y sus frases». Ver proposal.md, «Why».

## Goals / Non-Goals

**Goals:**
- Cambiar `preparar` por `control` con la misma lógica de umbral, duda y primer token.

**Non-Goals:**
- Tocar el umbral, el modelo o la forma de puntuar.
- Leer la foto de la bandeja.

## Decisions

1. **La opción se llama `control`.** Es corta y, con el tokenizador de Qwen2.5-1.5B-Instruct, un solo token (`control`, 2865), distinto del primero de las demás (`cart`, `c`, `album`, `ning`). Descartado `bandeja` (`band` · `e` · `ja`) y `seguridad` (`seg` · `uridad`), que son más tokens y se confunden con la seguridad del clasificador.
2. **La cinta y el control se separan por el sitio del aeropuerto.** Cinta: espera su equipaje facturado en la cinta. Control: está en el control de seguridad y mira la bandeja del escáner. Las dos son del aeropuerto, así que las frases resueltas del control hablan de la bandeja y del escáner.
3. **El criterio 6 se queda con «mira mi maleta».** En el control también pasa la maleta de cabina por el escáner, así que la frase vale para las dos. Así no se graba otro audio.

## Risks / Trade-offs

- La frontera nueva entre cinta y control no está probada en Colab. → Se prueba antes de archivar (tarea 3.2).
- libre_3 espera una opción que ya no existe y su test falla. → Lo decide Rares.

## Supuestos

1. Las frases nuevas son «Mira la bandeja» y «¿Está todo en la bandeja?» (criterio 3, control) y «¿Me he dejado algo en la bandeja?» (criterio 7).
2. Las frases resueltas del control son «Acabo de pasar el escáner, ¿sigue todo en mi bandeja?» y «I'm going through security, did I leave anything in the tray?». No son frases de la demo ni de la prueba a ciegas.
3. Se borran `c3_preparar_la_mochila.wav`, `c3_preparar_la_maleta.wav` y `c7_me_falta_algo.wav`. El autor graba `c3_mira_la_bandeja.wav`, `c3_esta_todo_en_la_bandeja.wav` y `c7_me_he_dejado_algo.wav`.
4. «Mira mi maleta» duda ahora entre la cinta y el control.
