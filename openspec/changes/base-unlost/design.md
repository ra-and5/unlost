# Design

## Context

El repo solo tiene el arnés de OpenSpec y el README: no hay código, ni `tests/`, ni dependencias. En el portátil hay Python 3.14 sin `pytest`, `whisper` ni `gTTS`; los modelos solo corren en Colab con GPU. Del notebook del profesor, probado el 02/12, se sabe que Whisper sin idioma transcribe en otro idioma y con erratas, y que los modelos dan seguridades que hay que filtrar con un umbral. Motivo y alcance, en `proposal.md`; comportamiento, en `specs/`.

## Goals / Non-Goals

**Goals:**
- Que toda la lógica de decisión (umbral, ninguna, duda, mensajes, registro) se pruebe en el portátil en segundos, sin GPU ni descargas.
- Que cada pieza se explique en la defensa en una frase y esté en un solo archivo.
- Que el notebook de entrega salga siempre del repo con un comando.

**Non-Goals:**
- Afinar el LLM o entrenar nada: se usa tal cual, con una pregunta cerrada.
- Que el clasificador acierte el 100 % de frases: si duda, pregunta.
- Crear ya `f1_carta.py`, `f2_timo.py` y `f3_maleta.py`: llegan con sus historias.

## Decisions

### 1. Un archivo por pieza y los modelos detrás de funciones pequeñas

```
unlost/
  perfil.py        Perfil (dataclass), validación y los dos perfiles de la demo
  registro.py      añadir una línea a registro.jsonl
  voz.py           transcribir(audio, idioma) con Whisper · hablar(texto, idioma) con gTTS
  clasificador.py  puntuar_opciones(frase) con el LLM · decidir(seguridades) · mensajes
  asistente.py     atender(audio, perfil): junta las piezas y devuelve la respuesta
tests/             un test_<archivo>.py por archivo
scripts/exportar_notebook.py
ejemplos/          audios de la demo y ejemplos.json
```

`asistente.atender` recibe las funciones de modelo como argumentos con valor por defecto (las reales). Los tests le pasan funciones de mentira que devuelven una respuesta fija. Los `import` de `whisper`, `transformers` y `gtts` van dentro de las funciones reales, así que importar `unlost` en el portátil no pide instalarlos.

*Alternativas:* clases con interfaces (más código que explicar para tres modelos) o `unittest.mock.patch` en los tests (esconde de qué depende cada pieza).

### 2. El LLM puntúa las opciones y no escribe la respuesta

Un LLM pequeño en local (Qwen2.5-1.5B-Instruct con `transformers`) recibe una pregunta cerrada: «¿Qué pide el viajero? carta, timo, maleta o ninguna», con una línea que describe cada opción. No se le deja generar texto libre: se calcula la probabilidad que da a cada una de las cuatro palabras como respuesta y se normalizan entre ellas (softmax de sus log-probabilidades). Eso es la «seguridad» de cada opción, y queda en el registro.

*Por qué:* da una seguridad real para cada opción (no una que el modelo se invente), nunca devuelve algo fuera de las cuatro opciones y funciona con cualquier idioma de entrada. Se explica en una frase: «miramos qué palabra cree el modelo que va detrás».
*Alternativas:* pedirle un JSON con la seguridad (se la inventa y a veces no es JSON), palabras clave (no generalizan y Whisper mete erratas), un clasificador zero-shot NLI (no es el LLM que pide el contexto y obliga a otro modelo).

### 3. El código decide con un umbral

`decidir(seguridades)` es una función pura:
1. Se ordenan las opciones por seguridad. Si la primera no llega al **umbral** (0,7), sale **duda**, y la pregunta es entre las dos opciones más probables. Si una de las dos es «ninguna», pregunta solo por la otra («¿Quieres que mire si el precio es justo?»). Antes se saltaba «ninguna» y cogía la tercera, y en la prueba a ciegas ofreció la maleta con 0,01.
2. Si no, y la primera es «ninguna», sale **ninguna**.
3. Si no, sale la primera: carta, timo o maleta.

Devuelve la elección y un motivo en texto («carta con 0,91, por encima del umbral 0,7»), que va al registro. El umbral es una constante al principio de `clasificador.py`.

*Ajuste con datos (Colab, 03/12):* el umbral empezó en 0,5. En la prueba a ciegas, «¿Eres del Barça o del Madrid?» salió carta con 0,504, y el acierto más flojo fue 0,81 («Me están choriendo», timo). Con 0,7 pasan todos los aciertos y se frena ese caso.
*Alternativa descartada:* un margen mínimo entre las dos primeras. Como las cuatro seguridades suman 1, con un umbral de 0,6 o más la segunda nunca pasa de 0,4 y el margen no decide nada; cualquier empate ya cae en duda por el umbral.

### 4. Los mensajes son textos fijos por idioma

Lo que Unlost dice en esta historia (no sé hacerlo y las tres cosas que sí hace, la pregunta de la duda, y una confirmación corta de la funcionalidad elegida mientras F1–F3 no existan) está escrito en un diccionario por idioma (`es` y `en`) en `clasificador.py`. El LLM no redacta nada aquí.
*Por qué:* el principio «el LLM interpreta, el código decide», y se prueba con un `assert` de texto.
*Alternativa:* que el LLM redacte la respuesta (más lento, no se puede probar, puede inventar).

### 5. El idioma del perfil manda en la entrada y en la salida

`transcribir(audio, idioma)` llama a Whisper con `language=idioma` y `hablar(texto, idioma)` a gTTS con `lang=idioma`. El idioma es el código ISO de dos letras del perfil (`es`, `en`), que vale tal cual para los dos. Whisper `small` en Colab (el `base` del notebook transcribió «¿Qué hayan la imagen?»).

### 6. Registro en JSON Lines

`registrar(entrada, ruta="registro.jsonl")` abre en modo añadir y escribe `json.dumps(entrada, ensure_ascii=False)` y un salto de línea. La entrada la arma `asistente.atender` con los campos de la spec: `fecha`, `oido`, `idioma`, `eleccion`, `seguridades`, `modelos`, `motivo`, `respuesta`. `registro.jsonl` va al `.gitignore`.
*Alternativa:* una base de datos o un CSV (sobra uno y el otro no guarda diccionarios).

### 7. Exportar con un script en biblioteca estándar

`scripts/exportar_notebook.py` construye el JSON del `.ipynb` (nbformat 4) a mano: una celda de instalación (`pip install openai-whisper gTTS`), y por cada archivo de `unlost/`, en el orden del punto 1, una celda markdown con su título y otra con su código. Las líneas `from unlost.<modulo> import ...` se quitan, porque en el notebook todo vive en el mismo espacio de nombres; por eso esos imports se escriben siempre en una sola línea. Al final, una celda por entrada de `ejemplos/ejemplos.json` (audio, perfil y criterio que demuestra) que llama a `atender`, reproduce el audio y enseña su línea del registro. Sale `entrega/unlost.ipynb`, que se ejecuta entero en Colab y se entrega con las salidas.
*Alternativas:* `jupytext` (hay que instalarlo y marcar celdas) y copiar a mano (el notebook y el repo acaban sin coincidir).

### 8. Tests en dos niveles

- **En el portátil, con `pytest`:** toda la lógica con modelos de mentira. Los criterios 1–6 se prueban sobre `decidir` y `atender` con seguridades fijas; el 7 y el 9 comprueban que la función de modelo recibe el idioma del perfil; el 8 lee el `registro.jsonl` de una carpeta temporal.
- **En Colab, a mano:** las frases reales de los criterios con Whisper, el LLM y gTTS de verdad. Esto lo comprueba y lo marca el autor.

## Risks / Trade-offs

- [El LLM de 1,5B clasifica mal frases cortas o en inglés] → el umbral convierte la duda en pregunta; se ajusta con las frases de ejemplo y, si no basta, se prueba Qwen2.5-3B.
- [Los tests de mentira prueban la decisión, no que el modelo acierte] → tarea manual en Colab con las frases de cada criterio; su resultado se guarda en el notebook.
- [gTTS necesita internet] → validado por el profesor; si falla, `atender` devuelve el texto igualmente y lo registra.
- [Quitar los imports internos con un patrón de texto] → la regla de una línea por import, y un test del script que comprueba que el notebook no tiene `from unlost`.
- [El modelo tarda en cargar en cada petición] → cada función real carga su modelo una vez y lo guarda en una variable del módulo.

## Supuestos para revisar

1. El LLM es **Qwen2.5-1.5B-Instruct**; Whisper, **`small`**. Se pueden cambiar sin tocar las specs.
2. **Umbral 0,7**, ajustado en Colab el 03/12 (empezó en 0,5 con un margen de 0,2, que se quitó).
3. En la duda Unlost pregunta entre **las dos opciones más probables**, no siempre entre carta y timo, y **solo por una** si la otra es «ninguna».
4. Mientras F1–F3 no existan, cuando elige una funcionalidad Unlost contesta con una **confirmación corta** («Vale, miro la carta») en el idioma del perfil.
5. Los idiomas admitidos en esta historia son **español e inglés**; añadir otro es añadir sus mensajes.
6. `atender` recibe **solo el audio y el perfil**; la imagen se añade con la primera funcionalidad que la use.
7. Perfiles de la demo: **«Lucía», española, celíaca y vegetariana, euros, equipaje de cabina**, y **«Tom», británico, alérgico a los frutos secos, sin dieta, libras, equipaje facturado**; destino, días y presupuesto inventados.
8. Los audios de ejemplo los graba el autor (uno por criterio 1–7, en `ejemplos/`), y en Colab el notebook **espera la carpeta `ejemplos/` subida junto a él** (el repo es privado y no se puede clonar sin credenciales).
9. El notebook se escribe en `entrega/unlost.ipynb` y **sí se versiona** la versión con salidas que se entrega.
10. En el portátil se trabaja con un **entorno virtual `.venv`** y `requirements-dev.txt` (solo `pytest`); las dependencias de Colab van en la celda de instalación del notebook.
