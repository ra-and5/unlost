# Design

## Context

Desde `control-en-vez-de-preparar` (08/12) el clasificador elige entre `carta`, `cinta`, `control` y `donde`. Tras la S3 la cinta sale. Ver proposal.md, «Why».

## Goals / Non-Goals

**Goals:**
- Quitar `cinta` con la misma lógica de umbral, duda y primer token.

**Non-Goals:**
- Tocar el umbral, el modelo o la forma de puntuar.
- Añadir frases resueltas nuevas para que los criterios 2 y 6 salgan `ninguna`.

## Decisions

1. **Se quitan las dos frases resueltas de la cinta y no se ponen otras.** Quedan ocho, dos por opción. Añadir una frase de equipaje que sea `ninguna` sería escribir la pregunta pensando en los criterios 2 y 6, y eso es ajustarla a lo que se evalúa. Descartado.
2. **Los criterios 2 y 6 esperan `ninguna`.** Decidido por Rares el 10/12. Sin la cinta, pedir que mire si sale la maleta es algo que Unlost no hace. El criterio 6 ya no es una frase ambigua entre dos funcionalidades, así que deja de ser el ejemplo de duda. La duda sigue cubierta por sus otros escenarios (la charla del Barça y la duda con `ninguna`).
3. **Se conservan los audios `c2_ya_sale_mi_maleta.wav` y `c6_mira_mi_maleta.wav`.** No hay que grabar nada.

## Risks / Trade-offs

- «Mira mi maleta» puede salir `control`, porque la maleta de cabina también pasa por el escáner, o duda entre control y ninguna. → Se mira en Colab (tarea 3.1) y, si pasa, se apunta como límite con sus números, sin retocar la pregunta.
- Con una opción menos cambian todas las seguridades, y la prueba a ciegas puede moverse. → Se apunta lo que salga en Colab.

## Supuestos

1. Ninguna frase de `libres.json` espera `cinta` (comprobado el 10/12).
2. `owl.py` y `vectores.py` no cambian: los usa el control.
3. El mensaje «no lo sé hacer» queda en «Puedo decirte qué puedes comer de una carta, mirar que no te dejes nada en la bandeja del control y decirte dónde estás.» y su versión en inglés.
