# Proposal

## Why

Como viajero que no entiende la carta de un restaurante, quiero mirarla con las gafas y preguntar «¿Qué puedo pedir?» para saber de un vistazo qué puedo comer, cuánto me cuesta en mi moneda y qué es típico del sitio, sin jugarme la salud.

Hoy, cuando el clasificador elige `carta`, Unlost contesta «Vale, miro la carta.» y ahí se para. Es la primera funcionalidad de las cuatro (Historia 2 del diario, 07/12) y la que más puntúa por la lógica del medio. Unlost decide el color de cada plato cruzando lo que pone la carta con el perfil del viajero, y no se inventa lo que la carta no dice.

## What Changes

- Cuando la elección es `carta` y llega una foto, Unlost lee la carta y localiza cada plato en ella.
- Cada plato sale con un color según el perfil del viajero. 🟢 Verde si puede comerlo y cuadra con su presupuesto. 🟡 Amarillo si puede comerlo pero se pasa. 🔴 Rojo si no puede comerlo. ⚪ Gris con «?» si la carta no aclara un alérgeno o la dieta, junto con la pregunta para el camarero en el idioma de la carta.
- La salud va antes que el precio. Los colores salen solo de lo que pone la carta, nunca de la memoria del LLM.
- Cada precio se convierte a la moneda del viajero («≈») con el cambio del día de un servicio web. Si el servicio no responde, se usa un cambio fijo guardado en el código, con su fecha.
- Por voz, Unlost recomienda platos verdes que son típicos del sitio. De cada uno da una línea que dice qué es y de dónde viene, sin hablar de ingredientes.
- Si la foto está borrosa o no es una carta, lo dice y pide otra. No se inventa platos.
- La foto marcada se guarda en `salidas/<nombre del audio>.jpg`, y el registro apunta cada plato con su color y el motivo, y de dónde salió el cambio.
- La demo gana ejemplos de la carta con su foto.

## Capabilities

### New Capabilities

- `carta`: leer la carta de una foto, decidir el color de cada plato según el perfil, convertir los precios a la moneda del viajero, recomendar por voz y avisar cuando la foto no vale.

### Modified Capabilities

Ninguna. La línea del registro ya admite datos de cada funcionalidad, y la demo ya pasa la imagen de cada ejemplo (cambio `cuatro-funcionalidades`).

## Fuera de alcance

- Leer los platos en voz alta sin foto (mejora para contar en la defensa).
- Elegir el restaurante. Eso no es la carta.
- Saber si un plato lleva un alérgeno cuando la carta no lo dice. Unlost no lo adivina, da la pregunta para el camarero.
- La leyenda de alérgenos por números (los 14 del Reglamento (UE) 1169/2011 con su número al pie de la carta). Se apunta como riesgo.
- Los paneles de estación (el segundo caso de uso de la idea) y el vídeo.
- El álbum, la cinta y haz la maleta, que van en sus ramas.

## Impact

- Código nuevo en `unlost/`, con la carta repartida en piezas pequeñas (cambio de moneda, reglas de color, lectura de la foto, imagen marcada) y sus tests con modelos de mentira.
- `unlost/asistente.py`: cuando elige `carta` con imagen, llama a la carta en vez de contestar solo «Vale, miro la carta.».
- Dependencias en Colab: un OCR que dé la posición de cada línea, Pillow para pintar los recuadros y el mismo Qwen2.5-1.5B de la base. La red solo para el cambio de moneda, y con reserva.
- `scripts/exportar_notebook.py` (instalación del OCR), `ejemplos/` (fotos de cartas y sus audios), README y `docs/guia.md`.
