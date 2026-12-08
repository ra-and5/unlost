# Proposal

## Why

Como viajero cansado esperando en la cinta, entre decenas de maletas negras que se parecen, quiero que las gafas me avisen cuando pase la mía, para no tener que fijarme en cada una ni llevarme otra por error.

Hoy, cuando el clasificador elige `cinta`, Unlost contesta «Vale, miro la cinta hasta que salga tu maleta.» y ahí se para. Es la funcionalidad con **vídeo**, que según el profesor da la nota más alta, y la que usa **CLIP**, que él pidió aprovechar. OWLv2 recorta las maletas de cada fotograma y CLIP dice cuál se parece a la tuya.

## What Changes

- El perfil gana cómo es tu maleta: una foto, una descripción corta («a red suitcase with a Buenos Aires sticker») o las dos.
- Con el vídeo de la cinta, Unlost analiza unos pocos fotogramas por segundo. En cada uno, OWLv2 recorta las maletas y CLIP compara cada recorte con tu foto y con tu descripción.
- El código decide con umbrales: es la tuya (verde), se parece (amarillo) o no. Solo avisa si la ve en **varios fotogramas seguidos**, para que un reflejo no dé una falsa alarma.
- Por voz: «Ahí viene tu maleta» y desde qué segundo, «Hay una parecida, compruébala» o «Todavía no veo tu maleta».
- En `salidas/` queda el vídeo con tu maleta recuadrada y el fotograma en que mejor se ve. El registro apunta los fotogramas analizados, la mejor puntuación, el segundo y los umbrales.
- Sin vídeo pide ver la cinta. Sin foto ni descripción de la maleta, pide cómo es.

## Capabilities

### New Capabilities

- `cinta`: reconocer tu maleta en el vídeo de la cinta por su foto o su descripción, avisar cuando aparece y no dar falsas alarmas.

### Modified Capabilities

- `perfil-viajero`: el perfil gana la foto y la descripción de la maleta.

## Fuera de alcance

- Seguir la misma maleta de fotograma en fotograma con un tracker. Basta con la puntuación por fotograma y la regla de varios seguidos.
- Varias maletas tuyas a la vez.
- Leer la etiqueta de facturación (es OCR, como la carta).
- Analizar el vídeo en directo. Se analiza el vídeo grabado, como en la demo.

## Impact

- Código nuevo en `unlost/`: la lógica de la cinta y CLIP detrás de una función pequeña. OWLv2 viene de `owl.py`, del control (`f2-control`).
- `unlost/perfil.py`: los campos de la maleta en `Perfil` y en Lucía y Tom.
- `unlost/asistente.py`: cuando elige `cinta`, llama a la cinta.
- Dependencias en Colab: `openai/clip-vit-base-patch32` con `transformers`, OpenCV para leer el vídeo (ya está en Colab).
- `scripts/exportar_notebook.py`, `ejemplos/` (vídeos, foto de la maleta y audios), README, `docs/guia.md` y `docs/decisiones.md`.
