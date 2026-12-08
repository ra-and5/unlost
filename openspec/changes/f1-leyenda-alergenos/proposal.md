# Proposal

## Why

Como viajero con una alergia, quiero que Unlost entienda los números de alérgenos de la carta para no ver en gris platos que la carta sí aclara.

Muchas cartas italianas no escriben «senza glutine» en cada plato. Ponen al lado del plato los números de sus alérgenos, como «(1, 7, 12)», y al pie la leyenda de los 14 alérgenos del Reglamento (UE) 1169/2011 («1. Cereali contenenti glutine… 8. Frutta a guscio…»). Pasa en dos de las cuatro cartas reales de Roma de la demo (`carta_rione_13.jpg` y `carta_voglia_di_pizza.jpg`). El cambio `f1-carta` dejó la leyenda fuera de alcance, y con esas cartas casi todo sale gris aunque la carta dice lo que lleva cada plato. El autor decidió el 07/12 meterla en la F1 antes de cerrar los ejemplos (tarea 5.1 de `f1-carta`).

## What Changes

- Si la foto tiene una leyenda de alérgenos, el código lee qué número corresponde a cada alergia del perfil («1» para el gluten, «8» para los frutos secos).
- De cada plato se leen los números de alérgenos que lleva al lado, entre paréntesis («(1, 7, 12)») o detrás de un guion («- 3, 7»).
- Un plato con su lista de números y sin el de la alergia cuenta como que la carta dice que no la lleva (apto). Si tiene el número, la carta dice que la lleva (no apto). Lo dice la carta, no el modelo.
- Sin leyenda en la foto, o en un plato sin números, todo sigue igual («no dice» si nada más lo aclara).
- El registro apunta la leyenda que se leyó y, en la cita de cada plato, su lista de números junto a la entrada de la leyenda.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `carta`: lo que la carta dice de cada alérgeno sale también de la leyenda numerada, además de lo que cita el LLM.

## Fuera de alcance

- La dieta (vegetariana) por la leyenda. El reglamento solo numera alérgenos, y los iconos (la hoja de `carta_mama_eat.jpg`) el OCR no los lee. Es un límite conocido.
- Números que el OCR no lee, como los superíndices pequeños, o una entrada de la leyenda partida en dos líneas del OCR.
- Leyendas con letras o símbolos en vez de números.
- Alergias que no son de los perfiles de la demo. La tabla de palabras de la leyenda tiene el gluten y los frutos secos, y se amplía añadiendo una fila.
- Suponer el orden del reglamento sin leyenda en la foto. Sin leyenda, el número no dice nada.

## Impact

- `unlost/lectura_carta.py`: leer la leyenda, leer los números de cada plato y aplicarlos a lo que dice la carta.
- `unlost/asistente.py`: `ver_carta` aplica la leyenda después de la extracción con el LLM y apunta la leyenda en el registro.
- Tests en `tests/test_lectura_carta.py` y `tests/test_asistente.py` con líneas de OCR de mentira sacadas de las dos cartas reales.
- `docs/guia.md` y README.
