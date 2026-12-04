# Tasks

## 1. Estructura y entorno

- [x] 1.1 Crear `unlost/__init__.py`, `tests/`, `requirements-dev.txt` (pytest), un test de humo que importa `unlost`, y añadir `registro.jsonl` al `.gitignore`. Hecho cuando `python -m pytest` en un `.venv` nuevo pasa con 1 test.

## 2. Perfil del viajero

- [x] 2.1 `unlost/perfil.py`: dataclass `Perfil` con los ocho campos y validación de equipaje (cabina o facturada) e idioma (`es` o `en`). Hecho cuando `tests/test_perfil.py` pasa con los escenarios «Perfil completo», «Equipaje no válido» e «Idioma no admitido».
- [x] 2.2 Añadir los dos perfiles inventados de la demo (supuesto 7 del design). Hecho cuando el test «Dos perfiles distintos» pasa: idioma, moneda, alergias y dieta distintos.

## 3. Registro

- [x] 3.1 `unlost/registro.py`: `registrar(entrada, ruta)` añade una línea JSON con `ensure_ascii=False`. Hecho cuando `tests/test_registro.py` pasa con «Varias peticiones seguidas» (dos líneas válidas, en orden, sobre una carpeta temporal) y con una entrada con tildes que se lee igual.

## 4. Elección de la funcionalidad

- [x] 4.1 `unlost/clasificador.py`: `decidir(seguridades)` con un umbral (0,7, ajustado en Colab), que devuelve elección y motivo. Hecho cuando `tests/test_clasificador.py` pasa con seguridades fijas para carta, timo, maleta, ninguna, duda por umbral (criterio 6 y los casos reales de libre_4 y libre_2) y una etiqueta desconocida que sale como duda.
- [x] 4.2 Mensajes fijos en `es` y `en`: no sé hacerlo con las tres cosas que sí hago (criterio 5), la pregunta de la duda entre las dos opciones más probables, o solo por una si la otra es ninguna (criterio 6 y libre_5) y la confirmación corta de cada funcionalidad. Hecho cuando los tests comprueban el texto de cada mensaje en los dos idiomas.
- [x] 4.3 `puntuar_opciones(frase)` con el LLM real (import dentro de la función, modelo cargado una sola vez, softmax sobre las cuatro opciones). Hecho cuando los tests siguen en verde sin `transformers` instalado y un test con un modelo de mentira comprueba que las seguridades suman 1.

## 5. Voz

- [x] 5.1 `unlost/voz.py`: `transcribir(audio, idioma)` con Whisper `small` y `language=idioma`, y `hablar(texto, idioma)` con gTTS y `lang=idioma` (imports dentro de las funciones). Hecho cuando `tests/test_voz.py` pasa sin `whisper` ni `gtts` instalados, con modelos de mentira que comprueban que reciben el idioma pedido.

## 6. Asistente

- [x] 6.1 `unlost/asistente.py`: `atender(audio, perfil, transcribir=..., puntuar=..., hablar=..., ruta_registro=...)` que transcribe en el idioma del perfil, decide, elige el mensaje, lo dice con voz y registra. Hecho cuando `tests/test_asistente.py` pasa con un test por criterio: 1–4 (elige carta, timo, maleta y carta en inglés), 5 (ninguna con su mensaje), 6 (duda con su pregunta), 7 (el transcriptor recibe `es`), 8 (la línea del registro tiene oído, elección, seguridades, modelos y motivo) y 9 (la voz recibe `es` y el texto de la respuesta).
- [x] 6.2 Si `hablar` falla (sin internet), `atender` devuelve el texto sin audio y lo apunta en el registro. Hecho cuando un test con un `hablar` que lanza una excepción pasa y el registro lo refleja.

## 7. Notebook de entrega

- [x] 7.1 `scripts/exportar_notebook.py`: celda de instalación y, por archivo de `unlost/` en orden, título markdown y código sin las líneas `from unlost.`. Hecho cuando `tests/test_exportar.py` pasa: el `.ipynb` es JSON válido nbformat 4, cada celda de código coincide con su archivo salvo esos imports y no queda ningún `from unlost`.
- [x] 7.2 `ejemplos/ejemplos.json` con una entrada por criterio 1–7 (audio, perfil, criterio) y celdas de demo que llaman a `atender`, reproducen el audio y enseñan su línea del registro. Hecho cuando el test del script comprueba que hay una celda de demo por entrada y `python scripts/exportar_notebook.py` escribe `entrega/unlost.ipynb`.

- [x] 7.3 Sección «Prueba a ciegas» con una celda por audio de `ejemplos/libres.json`, sin frase escrita. Hecho cuando los tests comprueban una celda por audio libre, que ninguno lleva frase y que todos los audios existen.
- [x] 7.4 Si en Colab no está `ejemplos/`, una celda antes de la demo pide los audios con `files.upload` y los guarda ahí. Hecho cuando los tests comprueban, con un Colab de mentira, que sin la carpeta los pide y los guarda en `ejemplos/`, que con ella no pide nada y que la celda va antes del primer ejemplo.

## 8. Comprobaciones a mano (las marca el autor)

- [x] 8.1 Grabar los audios de los criterios 1–7 y guardarlos en `ejemplos/`, con los nombres que dice `ejemplos.json`.
- [x] 8.2 Ejecutar `entrega/unlost.ipynb` entero en Colab con GPU y comprobar con los modelos reales que los criterios 1–7 y 9 eligen y responden como dice la spec; ajustar el umbral si hace falta.
- [x] 8.3 Escuchar las respuestas de gTTS en español y en inglés y comprobar que se entienden.

## Workflow follow-up

- Actualizar el apartado «Estado» del README cuando el autor dé la base por buena.
- Archivar el cambio con `/openspec-archive-change` para que las specs pasen a `openspec/specs/`.
