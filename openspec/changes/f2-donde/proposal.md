# Proposal

## Why

Como viajero que no conoce la ciudad, quiero hacerle una foto a lo que tengo delante y preguntar «¿Dónde estoy?» para saber en qué zona estoy y verlo en un mapa, sin depender del GPS. Lo dice el modelo mirando la foto.

Es la segunda funcionalidad de Rares (Historia 3) y sustituye al álbum del viaje. El reto técnico es que la posición sale solo de la imagen, con GeoCLIP, y que Unlost tiene que saber cuándo no se fía de lo que el modelo dice. Probado en local el 08/12 con GeoCLIP 1.3.0, acertó la zona en Roma, Madrid y Lisboa (de 0,4 a 2,2 km) y mandó un callejón genérico de Trastevere a Alemania (1.067 km).

## What Changes

- **BREAKING** La intención `album` desaparece y en su lugar entra `donde`. El clasificador elige `donde` con «¿Dónde estoy?» o «Where am I?». El criterio 10 de la base pasa de «hazme el diario del viaje» a «¿Dónde estoy?», con audios nuevos, y los mensajes que recuerdan lo que hace Unlost cambian «hacerte el diario del viaje» por «decirte dónde estás».
- Cuando la elección es `donde` y llega una foto, GeoCLIP da sus 3 puntos más probables con su probabilidad.
- Si esos 3 puntos están muy lejos unos de otros, Unlost dice que no está seguro y pide una foto de algo reconocible. No dice ningún sitio.
- Si están cerca, el punto más probable se pasa a un nombre de ciudad y de zona, y la voz dice «Estás en Roma, cerca de Pigna» en el idioma del perfil.
- Se pinta un mapa con los 3 puntos, que queda en `salidas/<nombre del audio>_<nombre de la foto>.png`.
- Sin foto, Unlost pide que se la hagan, como la carta.
- El registro guarda los 3 puntos con su probabilidad, la distancia entre ellos, si dudó y por qué, el nombre que dio y de dónde salió.
- El cuaderno gana los ejemplos de «¿Dónde estoy?» con sus fotos y cuenta los límites (acierta la zona y no la calle, con un sitio genérico se pierde, y las fotos famosas pueden estar en su entrenamiento).

## Capabilities

### New Capabilities

- `donde`: decir en qué ciudad y zona está el viajero a partir de una foto, enseñarlo en un mapa y decir que no está seguro cuando el modelo no se aclara.

### Modified Capabilities

- `eleccion-funcionalidad`: la opción `album` pasa a ser `donde`, y el criterio 10 cambia de frase.
- `registro-peticiones`: la lista de funcionalidades del registro cambia `album` por `donde`.

## Fuera de alcance

- El álbum del viaje, que se deja.
- La calle exacta o el monumento exacto. GeoCLIP acierta la zona, a uno o dos km.
- Usar el GPS del móvil o los metadatos de la foto. La posición sale solo de la imagen.
- Tablas de sitios, de monumentos o de frases por caso. Lo que se dice sale del modelo (el punto) y de un servicio que pone nombre al punto.
- Recomendar qué ver cerca o cómo llegar.
- Afinar GeoCLIP con fotos propias.

## Impact

- `unlost/donde.py` nuevo, con GeoCLIP detrás de una función pequeña, la duda por distancia, el nombre del punto y el mapa.
- `unlost/clasificador.py`: `album` pasa a `donde` en las opciones, la pregunta al LLM, los ejemplos resueltos y los mensajes.
- `unlost/asistente.py`: `atender` llama a la nueva funcionalidad y el registro gana el bloque `donde`.
- Tests nuevos en `tests/test_donde.py` y cambios en `tests/test_clasificador.py` y `tests/test_asistente.py`.
- `scripts/exportar_notebook.py`, `ejemplos/ejemplos.json` y un `ejemplos/donde.json` nuevo, README, `docs/guia.md`, `docs/decisiones.md` y el contexto de `openspec/config.yaml`, que todavía nombra el álbum.
- Dependencias nuevas en Colab, `geoclip` y las del mapa y el nombre (ver design).
- El umbral del clasificador se ajustó en Colab con `album`, así que hay que volver a comprobar los criterios 1 a 10 con `donde`.
