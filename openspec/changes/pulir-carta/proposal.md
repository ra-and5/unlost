# Proposal

## Why

Segundo cuaderno pulido antes de montar el final (repaso del 12/12). La carta real de la parte principal era Rione 13, que tarda 6 min 34 s y se corta en 55 platos. Un verde sin precio salía en la foto como «1 · », con el punto colgando. El cuaderno no decía por qué Lucía y Tom ven colores distintos con la misma carta, ni el límite de la pregunta del plato, y el anexo B contaba la historia en bloques largos sin un orden a la vista.

## What Changes

- La carta real de la parte principal pasa a ser **Da Enzo** (1 min 49 s, foto en la mesa, sin números de alérgeno), y Rione 13 va al anexo B con las demás.
- Una línea antes de los ejemplos con el contraste Lucía/Tom: los Bucatini all'amatriciana salen rojos para ella y verdes para él.
- El rótulo de un verde sin precio es solo su número.
- El límite de la pregunta pendiente, escrito en la parte principal.
- El anexo B empieza con una línea de tiempo (qué probamos, qué pasó y qué vino después), y los detalles siguen debajo.
- Tras la prueba en Colab del 13/12: la primera celda de código pide el `HF_TOKEN`, para que el permiso salga al empezar; la voz dice como mucho 3 verdes y cuenta los demás; y en la foto el gris lleva solo «?», con la pregunta para el camarero en la tarjeta.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: la carta real de la principal, el contraste, el límite y la línea de tiempo.

## Fuera de alcance

- La tarjeta con la foto pintada y el plato dibujado, que ya salen desde `pulir-base`.
- Leer las frases de alérgeno de Da Enzo. Sin números, sale gris y manda al camarero.

## Impact

`unlost/asistente.py` (rótulos), `unlost/carta.py` (la voz), `scripts/partes/carta.py`, `comun.py`, `scripts/exportar_notebook.py`, sus tests y los cuadernos regenerados.
