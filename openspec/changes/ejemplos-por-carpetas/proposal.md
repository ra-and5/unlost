# Proposal

## Why

Para probar un cuaderno por partes en Colab hay que subir sus ejemplos, y estaban los 35 archivos juntos en `ejemplos/`. Para `3-donde` había que buscar uno a uno 10 nombres entre 35. Si los cuadernos van por partes, los ejemplos también.

## What Changes

- Los audios, las fotos y el vídeo pasan a una carpeta por cuaderno, con el mismo nombre: `ejemplos/1-base/`, `ejemplos/2-carta/`, `ejemplos/3-donde/` y `ejemplos/4-control/`. Los JSON se quedan en `ejemplos/`, porque los lee el script y no se suben.
- Cada carpeta lleva todo lo que pide su cuaderno. Los 5 audios que usan dos cuadernos (`c10` y `c14` en la base y en ¿dónde estoy?, y los dos `c3` y `c7` en la base y en el control) están en las dos carpetas, y un test comprueba que las copias son idénticas.
- La celda de los ejemplos pide carpeta por carpeta: «Sube todo lo de `ejemplos/3-donde/`», y en Colab se elige con Ctrl+A. Solo pide las carpetas a las que les falta algo. El cuaderno de entrega pide las cuatro, una detrás de otra.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: los ejemplos se piden por carpetas.

## Fuera de alcance

- Que el cuaderno baje los ejemplos solo desde GitHub. El repo es privado hasta enero.

## Impact

`ejemplos/` (carpetas nuevas y rutas de los JSON), `scripts/partes/` (cada pieza con su `CARPETA`, y `subir_ejemplos` en `comun.py`), `scripts/hacer_carta_preparada.py`, los tests que nombran rutas de ejemplos, la guía, el README y los cuadernos regenerados.
