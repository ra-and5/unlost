# Proposal

## Why

Como viajero que pasa el control de seguridad del aeropuerto, quiero que Unlost entienda cuándo le pido que mire la bandeja del escáner, para que la petición llegue al control y no a otra funcionalidad.

El 04/12 la guía apuntó «haz la maleta» (`preparar`) como funcionalidad de Nikolas, pero lo que aprobó el profesor es el **control de seguridad**: que lo que entra en la bandeja del escáner salga igual (S2, 03/12). Este cambio va en `main` antes de abrir las ramas de Nikolas, para que el clasificador ya elija `control` y nadie parta de una opción que no se va a hacer.

## What Changes

- **BREAKING** La opción `preparar` pasa a ser `control`. Las opciones son `carta`, `cinta`, `control` y `album` (más `ninguna` y `duda`).
- La pregunta al LLM describe el control: está en el control de seguridad del aeropuerto y quiere saber si sigue en la bandeja del escáner todo lo que dejó. Las dos frases resueltas de `preparar` se cambian por dos del control, una en español y otra en inglés.
- Los mensajes de confirmación, de duda y de «no lo sé hacer» hablan del control, en español e inglés.
- Los ejemplos de la demo de los criterios 3 y 7 pasan a ser del control. El criterio 6 sigue siendo «mira mi maleta» y ahora duda entre la cinta y el control.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `eleccion-funcionalidad`: la opción `preparar` pasa a ser `control`, con sus escenarios 3 y 6.
- `registro-peticiones`: la lista de funcionalidades del registro cambia `preparar` por `control`.

## Fuera de alcance

- Lo que hace el control con la foto de la bandeja. Va en su historia y en su rama (`f2-control`).
- La prueba a ciegas (`ejemplos/libres.json`). libre_3 sigue esperando `preparar` hasta que Rares decida qué hacer con ella, porque solo él conoce la frase.
- Los campos `destino`, `dias` y `equipaje` del perfil. Se quedan, porque sirven de contexto del viaje para las demás funcionalidades.
- Los comentarios del código que nombran `preparar`. Se ponen al día en la limpieza final.
- Grabar los audios nuevos y probarlos en Colab. Lo hace el autor a mano.

## Impact

`unlost/clasificador.py`, `ejemplos/ejemplos.json`, los audios de los criterios 3 y 7, `tests/test_clasificador.py`, `tests/test_asistente.py`, `tests/test_exportar.py`, el notebook regenerado, el README y la guía.
