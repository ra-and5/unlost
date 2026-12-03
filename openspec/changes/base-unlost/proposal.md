# Proposal

## Why

Como viajero, quiero que Unlost entienda qué le pido para no tener que buscar cada función ni hablarle con palabras exactas.

Unlost todavía no tiene código. Antes de construir la carta, el timo o la maleta hace falta la base que comparten las tres: saber quién es el viajero, oír lo que pide en su idioma, decidir qué funcionalidad toca (o reconocer que no lo sabe), contestar por voz y dejar registro de cada decisión. Sin esa base, cada funcionalidad tendría que resolverlo por su cuenta y el notebook de entrega no tendría por dónde empezar.

## What Changes

- Perfil del viajero con solo los campos que lee alguna funcionalidad (idioma, moneda, alergias, dieta, presupuesto por plato, destino, días de viaje y tipo de equipaje) y dos perfiles inventados y muy distintos para la demo.
- Transcripción del audio con el idioma del perfil, sin dejar que el modelo lo adivine.
- Elección de la funcionalidad por la frase: un LLM pequeño responde a una pregunta cerrada (carta, timo, maleta o ninguna) y el código decide con un umbral de seguridad. Si la petición no es de Unlost, lo dice y recuerda las tres cosas que sabe hacer; si duda entre dos, pregunta en vez de adivinar.
- Respuesta en voz alta con gTTS en el idioma del perfil.
- Registro de cada petición en `registro.jsonl`: lo que oyó, la funcionalidad elegida (o ninguna), con cuánta seguridad, con qué modelos y por qué.
- Estructura del código en `unlost/` (un `.py` por pieza), tests de pytest con modelos de mentira en `tests/` y un script en Python estándar que junta los `.py` en el `.ipynb` de entrega.

## Capabilities

### New Capabilities

- `perfil-viajero`: los datos del viajero que Unlost usa para adaptar cada respuesta, y los perfiles de la demo.
- `eleccion-funcionalidad`: decidir, a partir de la frase del viajero, si pide la carta, el timo, la maleta, nada de eso, o si la frase es ambigua.
- `voz`: transcribir lo que dice el viajero y contestarle en voz alta, siempre en el idioma de su perfil.
- `registro-peticiones`: la traza de cada petición, que permite explicar por qué Unlost eligió lo que eligió.
- `notebook-entrega`: generar el `.ipynb` de entrega a partir del código del repositorio.

### Modified Capabilities

Ninguna. Es el primer cambio del proyecto.

## Fuera de alcance

- Lo que hace cada funcionalidad después de elegida. F1 (la carta), F2 (el timo) y F3 (la maleta) tienen su propia historia; aquí solo se elige cuál toca.
- Mirar la foto para elegir: en esta historia Unlost elige solo por la frase.
- Recordar conversaciones anteriores.
- Marcar la imagen de salida (recuadros, colores): llega con cada funcionalidad.
- Vídeo como entrada.
- Una API externa para clasificar o para la voz.

## Impact

- Código nuevo: paquete `unlost/` (`perfil.py`, `registro.py`, `voz.py`, `clasificador.py`, `asistente.py`), tests en `tests/` y el script de exportación.
- Dependencias: `openai-whisper`, `transformers` (LLM pequeño) y `gTTS` en Colab; `pytest` en el portátil. Los tests de la lógica no necesitan ninguna de las de Colab.
- Datos: `registro.jsonl` se genera al ejecutar y no se versiona; los audios de ejemplo de la demo sí se guardan en el repo.
- README: el apartado «Estado» pasa la base a hecha cuando se cierre el cambio.
