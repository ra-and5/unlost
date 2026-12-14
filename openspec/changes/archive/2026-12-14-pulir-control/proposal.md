# Proposal

## Why

Cuarto cuaderno pulido antes del final (repaso del 12/12). En la parte principal del control solo iba la pareja sin las llaves, que enseña que avisa, pero no la de con todo, que enseña que no da falsas alarmas. Cada pareja empezaba con una celda suelta `borrar_bandeja`, y en la foto de después solo se veía la de antes marcada, sin la de después al lado ni el parecido de cada objeto.

## What Changes

- Las dos parejas van en la parte principal, y el anexo D se queda con los límites.
- La foto de antes borra la bandeja que quedara de otra ejecución (`bandeja_nueva=True`), y desaparece la celda suelta.
- En la foto de después, la tarjeta enseña la de antes marcada al lado de la de después y una tabla objeto → parecido → color.
- Sin cambios de modelo (4 de 4 en Colab el 09/12).

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: las parejas del control y su tarjeta.

## Fuera de alcance

- Los umbrales y los modelos del control.

## Impact

`scripts/partes/comun.py` (la tarjeta), `scripts/partes/control.py`, sus tests y los cuadernos regenerados.
