# Guía de Unlost

Para Rares y Nikolas. Qué hay hecho, por qué está así, cómo estudiarlo y cómo seguir. Escrita el 03/12/2026 y puesta al día el 08/12. La base está terminada y se probó en Colab con los modelos de verdad en tres vueltas, con 12 de 14 ejemplos bien al final (§6). El 06/12 se le hizo el cambio común, con las cuatro funcionalidades en el clasificador, la imagen de las gafas en `atender` y las respuestas en `salidas/`. El 08/12 la opción `preparar` pasó a ser `control`, el control de seguridad, que es lo que aprobó el profesor para Nikolas.

## Índice

1. [Unlost en un minuto](#1-unlost-en-un-minuto)
2. [Lo que pide la práctica](#2-lo-que-pide-la-práctica)
3. [Cómo trabajamos y por qué](#3-cómo-trabajamos-y-por-qué)
4. [Qué hay en el repo](#4-qué-hay-en-el-repo)
5. [Cómo funciona la base, pieza a pieza](#5-cómo-funciona-la-base-pieza-a-pieza)
6. [Lo que no está hecho ni probado](#6-lo-que-no-está-hecho-ni-probado)
7. [Cómo estudiarlo (antes de la defensa)](#7-cómo-estudiarlo-antes-de-la-defensa)
8. [Cómo seguir, paso a paso](#8-cómo-seguir-paso-a-paso)
9. [Glosario](#9-glosario)

---

## 1. Unlost en un minuto

Unlost es un asistente de viaje para gafas de realidad aumentada. Las gafas le pasan **una imagen** (lo que ves) y **un audio** (lo que pides), y Unlost contesta **por voz** y con **la imagen marcada**. Conoce tu **perfil** (idioma, moneda, alergias, dieta, presupuesto, viaje) y adapta cada respuesta a ti.

Tendrá **cuatro funcionalidades, dos cada uno** (elegidas el 04/12):

| Funcionalidad | Ejemplo | Modelo principal |
|---|---|---|
| **La carta sin sustos** | Miras una carta en otro idioma y te marca cada plato en verde, amarillo o rojo según tus alergias, tu dieta y tu presupuesto | OCR + traducción + LLM |
| **Tu maleta en la cinta** | En la cinta de equipajes, te avisa cuando sale tu maleta. Con **vídeo** | OWL + CLIP |
| **El control de seguridad** | Miras la bandeja al dejarla en el escáner y al recogerla, y te dice si falta algo | OWLv2 (dónde hay objetos), CLIP (qué es cada uno) y DINOv2 (si es el mismo antes y después) |
| **¿Dónde estoy?** | Haces una foto de lo que tienes delante y te dice la ciudad y el barrio en un mapa, sin GPS. Sustituye al álbum del viaje desde el 08/12 | GeoCLIP |

**Ninguna está hecha todavía.** Lo que hay es **la base** que todas necesitan.

---

## 2. Lo que pide la práctica

| Qué | Detalle |
|---|---|
| Entrega | Un **comprimido** con el notebook `.ipynb` (con las salidas ya generadas), los **ejemplos de entrada y salida** con los que se ha validado y el **seguimiento final**, el **16/12 a las 23:59** en Moodle |
| Defensa | Oral e individual, seguramente el 17/12 (por confirmar). Cada uno tiene que poder explicar **todo** |
| Nota | 60 % implementación y seguimiento, 40 % defensa, con mínimo un 50 % en cada parte |
| Lo que puntúa | **La lógica del medio**, es decir, qué decide el sistema con lo que oye y ve. Oír (Whisper) y hablar (gTTS) son lo básico |
| Lo que no cuenta | Traducir sin más o guardar un historial no es una funcionalidad |
| Generalizar | Otros idiomas, otras cartas, otros países. Nada atado a una foto concreta |
| Todo en local | Los modelos corren en Colab con GPU. gTTS vale aunque use internet, lo validó el profesor |
| Demo | No es en directo. Ejemplos grabados y salidas ya generadas en el notebook |

---

## 3. Cómo trabajamos y por qué

### Dos sitios

- **La bóveda de Rares (Obsidian)** es donde se piensa. Enunciado, lo que dijo el profesor, el diario con cada decisión y la idea.
- **Este repo** es donde está el código. De aquí sale el notebook que se entrega.

### El código va en archivos `.py` y el notebook se genera

El profesor quiere un notebook, pero escribir directamente en un notebook tiene dos problemas. No se pueden hacer tests y los cambios en git son ilegibles (un notebook es un JSON enorme). Por eso el código vive en archivos `.py` dentro de `unlost/`, cada uno con sus tests, y un script (`scripts/exportar_notebook.py`) los junta en `entrega/unlost.ipynb`. **El notebook no se edita a mano**. Si hay que cambiar algo, se cambia el `.py` y se vuelve a generar.

### OpenSpec, una tarea cada vez

[OpenSpec](https://github.com/Fission-AI/OpenSpec) es una forma de planificar antes de programar. El recorrido de cada trozo de trabajo es este.

```
Historia con criterios (en el diario)
        │
        ▼
Propuesta (openspec/changes/<cambio>/)
   proposal.md   qué se hace y por qué, y qué queda fuera
   specs/        qué tiene que pasar, escrito como escenarios comprobables
   design.md     cómo se hace y qué alternativas se descartaron
   tasks.md      la lista de tareas pequeñas
        │
        ▼
Una tarea → su test pasa → un commit → la siguiente tarea
        │
        ▼
Archivar el cambio (las specs pasan a openspec/specs/, "lo que Unlost ya hace")
```

**Por qué así.** Cada criterio de aceptación de la historia se convierte en un escenario de la spec, cada escenario en un test y cada test prueba un trozo de código. Así se puede seguir el hilo desde «lo que pide el viajero» hasta la línea de código que lo cumple, y eso es justo lo que hay que contar en la defensa. Además, `git log` cuenta la historia del proyecto tarea a tarea.

### Cada decisión, en `docs/decisiones.md`

El detalle de cada decisión (alternativas, riesgos y supuestos) está en el `design.md` de su cambio. Para la presentación y la defensa hay un archivo común, `docs/decisiones.md`, con una fila por decisión: fecha, qué se decidió, por qué, lo que aprendimos y el enlace a su `design.md`. Las pruebas que salieron mal también entran. **Al unir cada rama a `main`, quien la ha hecho resume ahí sus decisiones.** Rares lo hace con la carta, y Nikolas hace lo mismo con sus ramas (la cinta y la que elija).

### Los tests usan modelos de mentira

Whisper, el LLM y gTTS solo corren en Colab. Para poder comprobar la lógica en el portátil en segundos, cada modelo está detrás de una función pequeña, y en los tests se cambia por una función «de mentira» que devuelve una respuesta fija. Así se prueba **lo que decide nuestro código**. Lo que **no** prueban es que el modelo real acierte, y eso se comprueba aparte, en Colab, con audios de verdad.

---

## 4. Qué hay en el repo

```
unlost/
├── unlost/                     el código de Unlost
│   ├── perfil.py               quién es el viajero
│   ├── registro.py             apuntar cada petición
│   ├── voz.py                  oír (Whisper) y hablar (gTTS)
│   ├── clasificador.py         decidir qué pide (el LLM puntúa, el código decide)
│   ├── cambio.py               el cambio de moneda, con Frankfurter y una tabla de reserva
│   ├── carta.py                decide: el color, la pregunta al camarero y la voz (con Qwen, solo para lo típico)
│   ├── frases_carta.py         lo que dice cada plato: tabla de frases en seis idiomas, notas y leyenda de alérgenos
│   ├── lectura_carta.py        lee la foto: EasyOCR, precios y platos
│   ├── imagen.py               pintar los recuadros de la foto de salida
│   ├── donde.py                ¿dónde estoy?: GeoCLIP, la duda por distancia, Nominatim y el mapa
│   └── asistente.py            junta todo en una sola función, atender()
├── tests/                      un archivo de tests por archivo de unlost/
├── scripts/exportar_notebook.py  genera el notebook de entrega
├── ejemplos/                   los audios y las fotos de la demo, ejemplos.json (con su frase), libres.json (prueba a ciegas), carta.json y donde.json
├── entrega/unlost.ipynb        el notebook que se entrega (generado, sin salidas todavía)
├── cuadernos/comparar_modelos.ipynb  la comparación de Qwen 1.5B, 3B y 7B con la carta (generado, no se entrega)
├── salidas/                    la respuesta hablada de cada petición, con el nombre de su audio (se genera, no se sube)
├── openspec/
│   ├── config.yaml             contexto y reglas del proyecto
│   ├── specs/                  lo que Unlost ya hace, una carpeta por capacidad
│   └── changes/                lo que se está construyendo, y en archive/ lo ya terminado
├── docs/guia.md                esta guía
├── docs/decisiones.md          una fila por decisión, para la presentación
├── requirements-dev.txt        lo que hace falta en el portátil (solo pytest)
└── pytest.ini                  configuración de los tests
```

---

## 5. Cómo funciona la base, pieza a pieza

### La historia que cumple

> Como viajero, quiero que Unlost entienda qué le pido para no tener que buscar cada función ni hablarle con palabras exactas.

Tiene 10 criterios de aceptación (están en `openspec/specs/`). En resumen, que Unlost elija bien entre la carta, la cinta, el control de seguridad y dónde estoy, también en inglés, que diga «eso no lo sé hacer» cuando no toca, que pregunte cuando la frase vale para dos cosas, que oiga y hable en tu idioma y que deje registro de todo.

### El recorrido de una petición

```
 audio de Lucía ─► transcribir ─► puntuar ─► decidir ─► mensaje ─► hablar ─► registrar
 "¿qué puedo       (Whisper,      (el LLM    (umbral)   (frase     (gTTS,    (una línea en
  comer aquí?"      en español)    da %)                 fija)      salidas/)  registro.jsonl)
```

Todo eso lo hace una sola función, `atender(audio, perfil, imagen=None)`, en `asistente.py`. `imagen` es la ruta de lo que ven las gafas, una foto o un vídeo. La base todavía no la abre, solo la apunta en el registro, y cada funcionalidad decide cómo leerla en su rama.

![Cómo funciona la base de Unlost](diagrama-base.png)

### `perfil.py`, quién es el viajero

Ocho campos, y cada uno está porque alguna pieza lo lee.

| Campo | Lo usa |
|---|---|
| `idioma` | Whisper (para oír) y gTTS (para hablar) |
| `moneda`, `alergias`, `dieta`, `presupuesto_plato` | La carta |
| `destino`, `dias`, `equipaje` | El contexto del viaje, para las funcionalidades que lo necesiten |

Si el idioma no es `es` o `en`, o el equipaje no es `cabina` o `facturada`, el perfil se rechaza con un error que dice qué está mal.

Para la demo hay **dos viajeros inventados**, a propósito muy distintos. Con la misma carta les tiene que salir una respuesta diferente, y eso demuestra que el perfil sirve.

| | Lucía | Tom |
|---|---|---|
| Idioma y moneda | español, euros | inglés, libras |
| Alergias y dieta | gluten, vegetariana | frutos secos, sin dieta |
| Presupuesto por plato | 15 € | 12 £ (unos 14,40 €) |
| Viaje | Roma, 4 días, cabina | Lisboa, 10 días, facturada |

**Por qué inventados.** El repo será público algún día y no debe llevar datos de nadie real.

### `voz.py`, oír y hablar

- `transcribir(audio, idioma)` usa **Whisper `small`** y le dice el idioma del perfil. **Por qué.** El 02/12, con el notebook del profesor, Whisper sin idioma transcribió una frase en español como si fuera hebreo. Y el modelo `base` escribió «¿Qué hayan la imagen?», así que usamos uno un poco mayor.
- `hablar(texto, idioma, ruta)` usa **gTTS** en el idioma del perfil. El notebook del profesor lo tenía en italiano. `atender` le pasa la ruta `salidas/<nombre del audio>.mp3`, así que `c1_que_puedo_comer.wav` deja su respuesta en `salidas/c1_que_puedo_comer.mp3`. **Por qué.** Antes todas se guardaban en `respuesta.mp3` y cada petición pisaba la anterior, y para el comprimido de la entrega hace falta la salida de cada ejemplo. Si la petición trae imagen, la salida lleva también su nombre (`salidas/c11_que_puedo_pedir_carta_preparada.jpg`).

### `clasificador.py`, decidir qué pide (lo más importante)

Esto es **la lógica del medio** de la base. Va en dos pasos, y la idea clave es que **el LLM interpreta y el código decide**.

**Paso 1, el LLM puntúa.** A un LLM pequeño (**Qwen2.5-1.5B-Instruct**) se le hace una pregunta cerrada, «¿qué pide el viajero? carta, cinta, control, donde o ninguna», con la frase del viajero. **No le dejamos escribir la respuesta.** Miramos cuánto espera el modelo el primer trozo (*token*) de cada una de las cinco palabras como respuesta (eso es la *log-probabilidad*) y lo convertimos en porcentajes que suman 100 % (eso es el *softmax*).

**Por qué solo el primer token.** Al principio sumábamos los de toda la palabra. Para Qwen, `album`, otra opción de entonces, es un token y `preparar` eran tres (`pre`, `par`, `ar`), y tras la primera prueba en Colab del 06/12 pensamos que la suma castigaba a las palabras largas. La segunda vuelta lo desmintió. Sumando y con el primer token salieron las mismas seguridades, así que la suma no castigaba a las largas y el fallo venía de otro sitio. Nos quedamos con el primer token porque es más simple. Basta con una sola pasada del modelo en vez de una por opción. Las cinco opciones empiezan por tokens distintos (`cart`, `c`, `control`, `don`, `ning`), así que el primero basta para distinguirlas, y el código avisa si un día dos empiezan igual.

**Ejemplos resueltos (few-shot).** La pregunta lleva diez frases ya resueltas, dos por opción (una en español y otra en inglés), que están en `EJEMPLOS_PREGUNTA`. Enseñan al modelo las dos fronteras que más fallaban. «Estoy en el aeropuerto y todavía no veo mi maleta» es cinta y «Acabo de pasar el escáner, ¿sigue todo en mi bandeja?» es control, aunque las dos pasen en el aeropuerto. «¿Dónde puedo cenar cerca del hotel?» es ninguna y «¿Cuál de estos platos no lleva lactosa?» es carta, aunque las dos hablen de comer. Ninguna es una frase de la demo ni de la prueba a ciegas, y un test lo comprueba, porque si no le estaríamos dando al modelo la respuesta de lo que evaluamos.

```
"¿qué puedo comer aquí?"  →  carta 90 %   cinta 3 %   control 3 %   donde 2 %   ninguna 2 %
```

**Por qué esas palabras.** El LLM puntúa la palabra de cada opción, así que cada una es corta y distinta. `control` es un solo token y no empieza como ninguna otra. La pregunta separa la cinta y el control por dónde estás en el aeropuerto, no por la palabra. La cinta es esperar el equipaje facturado, y el control es la bandeja del escáner. La maleta de cabina también pasa por el escáner, así que «mira mi maleta» (criterio 6) tiene que dudar entre las dos.

En la defensa se dice en una frase, «no le pedimos que conteste, miramos qué palabra cree el modelo que va detrás».

**Por qué así y no de otra forma.**

| Alternativa | Por qué no |
|---|---|
| Palabras clave («comer» → carta) | No generaliza. Falla con «what can I eat?», con otras formas de pedirlo y con las erratas de Whisper |
| Pedirle al LLM un JSON con su seguridad | Se inventa el número y a veces no devuelve un JSON válido |
| Que el LLM escriba la respuesta | Puede inventar, no se puede comprobar en un test y va contra el principio de que el código decide |

**Paso 2, el código decide.** La función `decidir` mira los porcentajes y aplica una regla.

| Regla | Qué pasa | Ejemplo |
|---|---|---|
| La primera no llega a **0,7** (umbral) | **Duda**. No se fía y pregunta | ninguna 59 %, donde 40 % |
| Si no | Elige la primera, que puede ser **carta, cinta, control, donde o ninguna** | carta 90 % |

**Por qué el umbral es 0,7.** Se ajustó con datos en Colab. Empezó en 0,5, y en la prueba a ciegas «¿Eres del Barça o del Madrid?» salió carta con 0,504, cuando el acierto más flojo dio 0,81. Con 0,7 pasan todos los aciertos y se frena ese caso. Antes había también un margen, lo mínimo que la primera tenía que sacarle a la segunda, pero con un umbral de 0,7 no decidía nada (los porcentajes suman 1) y se quitó.

**Lo que dice Unlost** son frases escritas a mano en español y en inglés, no las redacta el LLM.

| Caso | Lo que dice (Lucía) |
|---|---|
| Ninguna | «Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, avisarte cuando salga tu maleta en la cinta, mirar que no te dejes nada en la bandeja del control y decirte dónde estás.» |
| Duda entre dos funcionalidades | «No estoy seguro de lo que me pides. ¿Quieres que mire si ya sale tu maleta o que mire si está todo en tu bandeja?» |
| Duda entre una funcionalidad y «ninguna» | «No estoy seguro de lo que me pides. ¿Quieres que te diga dónde estás?» Solo ofrece la que tiene sentido, no una tercera que casi no puntúa |
| Cinta | Una confirmación corta («Vale, miro la cinta hasta que salga tu maleta.»). **Es provisional** hasta que la cinta exista en su rama. La carta, dónde estoy y el control ya contestan con lo que ven |

### `registro.py`, dejar rastro de todo

Cada petición añade una línea a `registro.jsonl`.

```json
{"fecha": "2026-12-06T18:20:05", "audio": "ejemplos/c5_que_tiempo_hace.wav", "imagen": null,
 "oido": "¿Qué tiempo hace mañana?", "idioma": "es", "eleccion": "ninguna",
 "seguridades": {"carta": 0.04, "cinta": 0.04, "control": 0.04, "donde": 0.03, "ninguna": 0.85},
 "modelos": {"transcripcion": "whisper-small", "clasificacion": "Qwen/Qwen2.5-1.5B-Instruct", "voz": "gTTS"},
 "motivo": "ninguna con 0.85, por encima del umbral 0.7",
 "respuesta": "Eso no lo sé hacer. ...", "audio_respuesta": "salidas/c5_que_tiempo_hace.mp3", "error_voz": null}
```

**Por qué.** En la defensa se puede enseñar **por qué** Unlost eligió lo que eligió, con números. Y los tests pueden leerlo para comprobar que todo pasó como debía.

Si gTTS falla (por ejemplo, sin internet), Unlost devuelve igualmente la respuesta escrita, deja `audio_respuesta` vacío y apunta el error en `error_voz`.

### `asistente.py`, juntarlo todo

`atender(audio, perfil, imagen=None)` encadena las piezas y devuelve lo que oyó, lo que eligió, el texto y la ruta del audio de la respuesta en `salidas/`. Recibe los modelos como argumentos (por defecto, los de verdad) para que los tests puedan pasarle los de mentira.

### `scripts/exportar_notebook.py`, el notebook de entrega

Genera `entrega/unlost.ipynb` con este orden. Una celda que instala Whisper y gTTS, después cada archivo de `unlost/` con su título, y al final la demo. La demo tiene una celda por ejemplo de `ejemplos/ejemplos.json`, que reproduce tu pregunta, enseña qué oyó y qué eligió («se esperaba carta»), reproduce la respuesta y debajo su línea de registro. Si el ejemplo lleva un campo `imagen` (una foto o un vídeo), la celda se la pasa a `atender`. Los de la base no lo llevan, y cada funcionalidad añadirá los suyos.

Después viene la **prueba a ciegas**, cinco audios de `ejemplos/libres.json` que no tienen la frase escrita en ningún sitio. Solo se sabe qué perfil habla y qué debería elegir Unlost, así que se comprueba si acierta con frases que no se usaron al programarlo.

### Los tests

Hay 272, uno o varios por cada escenario de las specs. En `tests/test_asistente.py` hay un test por cada criterio de la historia (del 1 al 10), con Lucía y Tom, más uno de que dos peticiones no se pisan en `salidas/` y otro de que la imagen llega al registro. Los de la carta están en `test_cambio.py`, `test_carta.py`, `test_lectura_carta.py`, `test_imagen.py` y al final de `test_asistente.py`, con OCR, LLM y cambio de mentira.

### La carta sin sustos, pieza a pieza (rama `f1-carta`)

> Como viajero que no entiende la carta de un restaurante, quiero mirarla con las gafas y preguntar «¿Qué puedo pedir?» para saber de un vistazo qué puedo comer, cuánto me cuesta en mi moneda y qué es típico del sitio, sin jugarme la salud.

Es la Historia 2 del diario, con 10 criterios. Están en `openspec/specs/carta/`. Los supuestos del design se aceptaron de forma provisional el 07/12 y se revisan después de probarla en Colab.

**El recorrido.** Cuando el clasificador elige `carta` y llega una foto, `atender` llama a `ver_carta`:

```
 foto ─► EasyOCR ─► ¿vale? ─► platos ─► qué dice ─► color ─► foto marcada + recomendación por voz
          (líneas    (precios  (E o B)   la carta    (reglas   (salidas/<audio>_<foto>.jpg)
          con caja)  y nitidez)          (tabla,     en código)
                                          notas y
                                          leyenda)
```

**1. ¿La foto vale?** (`lectura_carta.py`). Si el OCR no lee ningún precio (un cartel del metro) o lee con poca confianza (una foto movida), Unlost dice que no ve una carta y pide otra. No se inventa platos.

**2. De líneas a platos.** El OCR da líneas sueltas, y un plato son varias (nombre, descripción y precio). Si la carta numera los platos, se agrupa de un número al siguiente (E, lo que sugirió el profesor). Si no, se agrupa por posición, cada plato hasta su precio (B). El registro apunta qué método se usó. Antes había un camino A en el que Qwen decía qué líneas iban juntas, y se quitó con el recorte del código del 07/12, porque Qwen no sabía leer la carta.

**3. Qué dice la carta de cada plato** (`frases_carta.py`, cambio `f1-frases-carta`). Lo lee **solo el código** con una tabla de frases en seis idiomas (italiano, español, inglés, francés, alemán y portugués). «senza glutine» o «gluten free» dicen que no lleva gluten, «contiene glutine» o nombrar el gluten sin negarlo dicen que sí. Nombrar un fruto seco («pistacchio») es decir que lo lleva. «vegetariano» dice que es vegetariano, y la carne o el pescado que se nombran («carne», «guanciale») que no. Lo negado no cuenta («pasta senza glutine», «senza carne»), y si hay una frase de cada tipo, gana que lo lleva. Las notas que valen para todos los platos («Nessun piatto contiene frutta a guscio, tranne il n. 7») se aplican donde el plato no dice nada, menos a los de la excepción. El idioma de la carta sale de esas mismas frases. Lo que no aclaran ni la tabla, ni las notas, ni la leyenda, se queda en «no dice» y sale gris con su pregunta al camarero. **Por qué.** El 07/12 probamos Qwen 1.5B con la carta preparada de tres formas y falló en las tres. En la comparación de modelos de Colab, ni el de 3B ni el de 7B en 4 bits pasaron de 3 de 7 (está en el notebook y en `docs/decisiones.md`). Encuentran la frase pero no saben qué significa, y lo que afecta a la salud no puede depender de eso. Con el OCR de verdad y sin LLM, la carta preparada da los 7 colores esperados con Lucía y con Tom.

**3 bis. La leyenda de alérgenos por números** (cambio `f1-leyenda-alergenos`). Muchas cartas italianas no escriben «senza glutine» en cada plato. Ponen al lado los números de sus alérgenos, «(1, 7, 12)» o «- 3, 7», y al pie la leyenda de los 14 del Reglamento (UE) 1169/2011, «(1) glutine … (8) frutta guscio». Si la foto trae esa leyenda (una línea habla de alérgenos o del 1169), **el código** busca en ella el número de cada alergia del perfil, con las palabras que nombran cada alergia en la tabla de frases, que tiene también la forma del reglamento («cereali contenenti glutine»). Lee el número de la foto y no supone el orden del reglamento. Después mira la lista de cada plato.

| El plato | Lo que dice la carta |
|---|---|
| Con lista y sin el número («- 3, 7» para el gluten) | No lo lleva, apto |
| Con lista y con el número («(1, 7)») | Lo lleva, no apto |
| Sin lista, o la carta sin leyenda | Lo de antes, y si nada lo aclara, «no dice» |

Si una frase dice que un plato lleva algo y la leyenda dice que no, gana que lo lleva, porque la salud va primero. Las líneas de la leyenda se apartan antes de juntar los platos, porque en una carta numerada se pegarían al último y sus números lo dejarían en rojo. Las listas también se quitan del nombre del plato, para que la voz no diga «Tiramisù - 3, 7». El registro apunta la entrada de la leyenda de cada alergia, y la cita del plato es su lista junto a esa entrada, por ejemplo «(1, 7) · (1) glutine». **Por qué sin el LLM.** Es una regla fija que se lee con el código, y así no depende de que Qwen sepa qué es el «1».

**4. El color, con reglas en código.** Primero la salud y después el precio.

| Color | Cuándo | Ejemplo con Lucía (celíaca, vegetariana, 15 €) |
|---|---|---|
| 🔴 Rojo | La carta dice que lleva algo que no puede comer | Carbonara, «guanciale» |
| ⚪ Gris con «?» | La carta no aclara un alérgeno o la dieta | Tagliatelle ai funghi, sin nada del gluten. Debajo, «Questo piatto contiene glutine?» |
| 🟢 Verde | Puede comerlo y no pasa de su presupuesto | Cacio e pepe, «senza glutine, vegetariano», 12 € |
| 🟡 Amarillo | Puede comerlo pero se pasa | Risotto ai funghi, 18 € |

La pregunta al camarero sale de frases fijas en seis idiomas (y en inglés para los demás), porque afecta a la salud y no queremos que el LLM la traduzca mal.

**5. El precio en tu moneda** (`cambio.py`). Se pide el cambio del día a **Frankfurter** (tipos del Banco Central Europeo, gratis y sin clave, comprobado el 07/12). Si no responde, se usa una tabla fija con su fecha y Unlost sigue funcionando. El registro apunta si el cambio salió de la web o de la tabla. Se ve como «12 € ≈ 10,01 £». Tom tiene 12 £ por plato, unos 14,40 €, así que con la misma carta que Lucía le salen platos amarillos.

**6. La recomendación por voz** (`carta.py`). La voz dice **todos los verdes**. Qwen solo responde cuáles son típicos de la cocina del país del idioma de la carta (it → italiana), y esos van primero, con «típico de Italia» o «a typical Italian dish». No se pregunta por el destino del perfil, porque a Tom, que va a Lisboa, le salió la amatriciana «typical of Lisboa» con una carta romana. Los demás van del más barato al más caro. Los tres primeros llevan su porqué (vegetariano, sin gluten según la carta, el precio) y los demás se nombran («También puedes pedir…»). Todo lo que se dice lo escribe el código, así que la voz nunca nombra un ingrediente (criterio 8). **Por qué así.** Al principio Qwen escribía una línea por plato y el código la filtraba (ingredientes, alérgenos, idioma, nombre repetido). Salieron «tonnarellis italianos con queso y pimienta» y «un plato típico de tonnarella», y en Colab casi todas acababan descartadas y la voz se callaba verdes. Con el recorte del código del 07/12, la frase pasó a escribirla el código.

> «Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €.»

**7. La foto marcada** (`imagen.py`). Un recuadro del color de cada plato con su precio, o con el «?» y la pregunta, en `salidas/<nombre del audio>_<nombre de la foto>.jpg`, para que la misma pregunta con varias cartas no se pise. `imagen.py` no sabe nada de cartas, así que lo pueden usar las demás funcionalidades.

**En el notebook, en dos partes** (`ejemplos/carta.json`). En «Cómo funciona», `carta_preparada.png`, una carta de prueba que hicimos nosotros para que salgan los cuatro colores, con Lucía y con Tom. Debajo de cada ejemplo, `ver_ejemplo` compara plato a plato el color que sale con el esperado (✓ o ✗), en orden, porque el OCR puede leer mal alguna letra del nombre. En «Pruebas con cartas reales de Roma», cuatro cartas de verdad (Rione 13, Da Enzo, Voglia di Pizza y Mama Eat) sin colores esperados, para ver qué hace con cartas que no hemos preparado. Al final, el cartel del metro del criterio 9.

**Lo que no hace.** No sabe si un plato lleva un alérgeno cuando la carta no lo dice. No saca la dieta de la leyenda, porque el reglamento solo numera alérgenos, ni lee los iconos de la hoja de los platos vegetarianos (el OCR no los ve). No lee los números que el OCR no ve, como los superíndices. No lee la carta en voz alta sin foto y no elige restaurante.

### ¿Dónde estoy?, pieza a pieza (rama `f2-donde`)

> Como viajero que no conoce la ciudad, quiero hacerle una foto a lo que tengo delante y preguntar «¿Dónde estoy?» para saber en qué zona estoy y verlo en un mapa, sin depender del GPS. Lo dice el modelo mirando la foto.

Es la Historia 3, con 7 criterios, y sustituye al álbum del viaje desde el 08/12. Los criterios están en `openspec/specs/donde/`. Todo el código cabe en `donde.py` (las piezas) y `ver_donde` en `asistente.py` (las junta, como `ver_carta`).

**El recorrido.** Cuando el clasificador elige `donde` y llega una foto, `atender` llama a `ver_donde`:

```
 foto ─► GeoCLIP ─► ¿duda? ─────────► nombre ─────► frase ─► voz + mapa
         (3 puntos   (distancia entre  (Nominatim,    (fija      (salidas/<audio>_<foto>.png)
         con su      los 3, más de     ciudad y       por
         probabilidad) 25 km = duda)   barrio)        idioma)
```

**1. GeoCLIP da 3 puntos.** Es un modelo que aprendió a relacionar fotos con su posición en la Tierra. Compara la foto con una galería de 100.000 puntos y devuelve los 3 más probables con su probabilidad. Se carga una vez y va a la GPU si la hay. Sin GPS ni EXIF, la posición sale solo de lo que se ve.

**2. ¿Se fía? Por la distancia, no por la probabilidad** (`duda`). La probabilidad del primero sale siempre entre 0,006 y 0,012, porque GeoCLIP la reparte entre los 100.000 puntos, así que no dice nada. Lo que sí dice algo es si los 3 puntos caen juntos. Si alguno de los otros dos está a más de **25 km** del primero (fórmula del haversine), Unlost duda, dice que no está seguro y pide una foto de algo reconocible, sin nombrar ningún sitio. 25 km es el tamaño de un área metropolitana. Con 10 dudaría dentro de la misma ciudad, y con 50 dejaría pasar Madrid y Alcalá, que están a 30 km. Se ajusta en Colab con las distancias del registro, como el umbral del clasificador.

**3. Del punto al nombre, con Nominatim** (`nombre_del_punto`). Es el buscador de OpenStreetMap. Se le pasan las coordenadas y el idioma del perfil y devuelve la ciudad y el barrio («Roma» y «Pigna» para Lucía, «Rome» para Tom). «Cerca de» es el barrio y nunca el monumento, porque GeoCLIP se equivoca en uno o dos km y decir el sitio más cercano sonaría preciso y sería falso. Si Nominatim falla, Unlost dice «Estás aquí.» con el mapa, y el registro apunta por qué. **Por qué sin reserva sin conexión.** Se pensó en `reverse_geocoder` para decir al menos la ciudad sin red, y se quitó, porque la voz con gTTS también necesita internet y sin red Unlost no habla igualmente. Era una dependencia y un camino de código más para nada. **Por qué no Qwen.** Se inventaría qué hay en esas coordenadas, y el LLM no decide.

**4. La frase y el mapa.** La frase es una plantilla del idioma, no de cada sitio («Estás en {ciudad}, cerca de {zona}.»), y un test comprueba que `donde.py` no nombra ninguna ciudad ni monumento (criterio 6). El mapa lo pinta `staticmap` con el fondo de OpenStreetMap y los 3 puntos, el primero en rojo y encima. Sale también cuando duda, para que se vea por qué. Si no se puede pintar, la voz sale igual.

**5. El registro** gana un bloque `donde` con los 3 puntos y su probabilidad, la distancia mayor, si dudó y por qué, la ciudad y la zona o por qué no hay nombre, y el mapa o por qué no lo hay (criterio 7).

**En el notebook** (`ejemplos/donde.json`). Seis fotos, cada una con su autor y su licencia. El Panteón, Trevi y el Vicolo del Cedro (un callejón de Trastevere, el criterio 4) con Lucía, el tranvía 28 en Alfama con Tom, y dos fotos nuestras que no están en internet, una azotea de Callao en Madrid y la ladera de Tâmpa en Brașov. `ver_ejemplo` enseña la foto, el mapa y a cuántos km del sitio real cae el punto. Las coordenadas reales solo las usa el cuaderno, Unlost no las conoce.

**Lo que no hace** (los límites del cuaderno, criterio 5). Acierta la zona y no la calle. Con un sitio genérico se pierde, y si los 3 puntos caen juntos en otro sitio lo dice sin dudar, porque la regla de los 25 km no puede cazar un error seguro. Las fotos famosas pueden estar en el entrenamiento de GeoCLIP, y acertarlas puede ser memoria, por eso están las dos nuestras.

---

## 6. Lo que no está hecho ni probado

Para ser conscientes de dónde estamos de verdad.

| | Estado |
|---|---|
| Lógica de la base (perfil, decisión, mensajes, registro, notebook) | ✅ Hecha y con tests |
| **Whisper, Qwen y gTTS de verdad** | ✅ **Probados en Colab el 03/12, en tres vueltas** (abajo). Queda abierto el criterio 6 |
| Audios de la demo | ✅ Grabados, los 9 de los criterios (con los tres nuevos del 06/12) y 5 libres para la prueba a ciegas |
| Cambio común (06/12) | ✅ Hecho con tests y probado en Colab en tres vueltas. Al final, 8 de 9 criterios y 3 de 5 a ciegas. **c6 queda como límite conocido** (abajo) |
| Usar la imagen | 🟡 La base elige solo por la frase. La carta ya lee la foto en `f1-carta` |
| **La carta sin sustos** | ✅ **Hecha con tests en `f1-carta`, con la leyenda de alérgenos por números.** Fotos, audios y cuaderno en dos partes hechos. ✅ Probada en Colab el 07/12 y archivada |
| **¿Dónde estoy?** | ✅ **Hecha con tests, probada en Colab el 08/12 y archivada el 09/12**, con sus audios y sus seis fotos. Acierta la zona en cinco de seis. Brașov cae en Italia sin dudar y la prueba a ciegas baja a 1 de 5, los dos como límites |
| **El control de seguridad** | ✅ **Hecho con tests, probado en Colab el 09/12 y archivado el 09/12**, con sus audios y tres fotos de una bandeja nuestra. Las cuatro fotos dieron lo esperado. Los umbrales salen de una sola bandeja, como límite |
| **La cinta** | 🟡 En su rama (`f3-cinta`), de Nikolas |

### Lo que dijo el profesor en la S2 (03/12)

| Parte | Lo que dijo |
|---|---|
| La base | Bien. Preguntó **cómo decide el LLM y dónde está el prompt**: hay que saber explicar `clasificador.py` sin mirar, porque en la defensa van a ir por ahí |
| F1 · La carta | Muy bien. OCR + traducción + afinidad con el perfil, y el mismo LLM puede hacer la afinidad |
| F2 · ¿Me timan? | **Se parece mucho a la carta** (las dos son leer texto y razonar con el LLM). La cambiaría. **Se cae. La nueva, por decidir** (abajo, la candidata) |
| F3 · La maleta | Vale si usamos **un detector específico** (el YOLO normal no reconoce un cargador), no el que nos dan |
| Ideas suyas | Algo con **aviones o aeropuertos**, un **álbum de fotos del viaje** en un mapa (falta el modelo de IA) o sacarle partido a **CLIP**, que casi nadie usa. Modelos en Hugging Face y texto con spaCy |
| Vídeo | Las notas más altas serán de quien tenga vídeo |
| Código | El generado con IA se nota: comprobaciones de sobra y archivos larguísimos. **Lo justo**, ordenado y que sepamos llegar rápido a cada cosa. Al final, una versión limpia |
| Pareja | Cada uno una funcionalidad en paralelo, y los dos entendiéndolo todo |

### Dónde estamos (03/12, después de la S2)

**Fase: la base (el orquestador) está hecha y probada. Las funcionalidades, sin empezar.**

| | Estado |
|---|---|
| Cuántas | **Cuatro, dos cada uno** («serían dos y dos», S2) |
| F1 · La carta sin sustos | ✅ Fija. Al profesor le gusta |
| ¿Me están timando? | ❌ **Se cae**: es leer texto y razonar con el LLM, igual que la carta |
| Las otras tres | ✅ **Tu maleta en la cinta, el control de seguridad y ¿Dónde estoy?** El 04/12 se apuntó «haz la maleta», pero lo que aprobó el profesor para Nikolas es el control (cambiado el 08/12). El álbum del viaje se cambió por ¿Dónde estoy? el 08/12. Fuera «¿qué estoy viendo?» y haz la maleta |
| Reparto | ✅ **Rares: la carta y ¿Dónde estoy? (antes el álbum). Nikolas: el control de seguridad y la maleta en la cinta.** Cada uno, sus dos funcionalidades en su propia rama, y al final los dos lo entendemos todo |

**La regla del profesor para elegir:** vale cualquiera, siempre que no repita lo que ya hace otra funcionalidad y tenga **su propio modelo de IA como pieza principal**. Si se puede hacer solo con metadatos o reglas, es ingeniería, no IA.

#### Las candidatas

En la conversación de la S2 hablamos los tres y no siempre queda claro quién dijo cada cosa. Lo que pone «se habló» es eso.

| Idea | Qué hace | Modelo | Lo que se habló |
|---|---|---|---|
| **Tu maleta en la cinta** | En la cinta de equipajes, detecta las maletas que pasan y te avisa cuando sale la tuya. La reconoce por una foto que hiciste antes del viaje o por cómo la describes («roja con una foto de Buenos Aires») | OWL (detector de vocabulario abierto) + CLIP. Con **vídeo** de la cinta | Encaja con el vídeo. Comparar foto con foto no es lo fuerte de CLIP. Con texto acierta lo general («maleta roja»), pero con detalles finos puede fallar: hay que probarlo. OWL y CLIP se pueden combinar |
| **¿Qué estoy viendo?** | Delante de un monumento, el LLM saca los sitios de tu destino y CLIP dice cuál tienes delante | CLIP + el LLM de la base | Un modelo que ya ve imágenes lo describiría solo. CLIP le da sentido si se compara con una lista de monumentos |
| **Álbum del viaje** | CLIP pone una etiqueta a cada foto (museo, playa, comida) y con eso se monta el diario del viaje | CLIP (+ spaCy para el texto) | El concepto le gusta. Con solo los metadatos de las fotos sería ingeniería, así que el modelo tiene que ser CLIP |
| **Control de seguridad** | Detecta lo que has dejado en la bandeja del escáner | YOLO u OWL | Lo vio más como otro caso de uso de detectar objetos que como una funcionalidad nueva |
| **Haz la maleta** (la antigua F3) | Con las cosas en la cama, dice qué falta y qué no puede ir en cabina | OWL (el YOLO normal no reconoce un cargador) | Vale con un detector específico. **Por decidir:** juntarla con la de la cinta o quitarla |

#### Siguiente paso, los dos

1. ✅ Elegidas y repartidas: **Rares, la carta y ¿Dónde estoy? (antes el álbum). Nikolas, el control de seguridad y la maleta en la cinta.** Cada uno hace las suyas. Ojo: la cinta y el control usan las dos OWL. El control destaca por su lógica (comparar la bandeja antes y después del escáner, objeto a objeto), la cinta por CLIP y el vídeo, y el álbum tiene que llevar CLIP como pieza principal, no metadatos.
2. ✅ **El cambio común en la base, antes de las ramas** (06/12, archivado el 07/12 en `openspec/changes/archive/2026-12-07-cuatro-funcionalidades/`). El clasificador elige entre `carta`, `cinta`, `preparar` y `album`, `atender` recibe la imagen y cada respuesta queda en `salidas/`. Probado en Colab, con c6 como límite conocido.
3. **Abrir las ramas desde `main`.** ✅ `f1-carta` (07/12). Antes de las de Nikolas, el cambio `control-en-vez-de-preparar` (08/12).
4. **Cada funcionalidad, su rama** (`f1-carta`, …), con su historia, su `propose` de OpenSpec y su PR, que revisa el otro.
5. **Código corto y claro.** El profesor avisó de que el código hecho con IA se nota por las comprobaciones de sobra y los archivos larguísimos.

### Lo que hemos probado en Colab (03/12)

Con las opciones de entonces (carta, timo y maleta). Con el cambio común hay que volver a probarlo.

| Vuelta | Resultado |
|---|---|
| 1 · Los 9 audios de los criterios | 8 de 9. Falló el criterio 6 de entonces, «¿Esto está bien?»: sin la foto no es ambigua y salió ninguna (89 %). Se cambió la frase |
| 2 · **Prueba a ciegas**, 5 frases que solo conocía Rares | 4 de 5. Entiende jerga: «¿Qué se puede morfar acá?» → carta (90 %) y «Me están choriendo» (así lo oyó Whisper) → timo (81 %). «¿Eres del Barça o del Madrid?» salió carta con 50,4 % |
| 3 · Todo, con el umbral en 0,7 y la pregunta de duda nueva | **12 de 14.** El Barça ya no actúa, pregunta. La duda entre timo y ninguna pregunta solo «¿Quieres que mire si el precio es justo?» |

**Cerrado con el cambio común:** el criterio 6 de entonces, «¿Merece la pena comer aquí?», salía timo (95 %) y esperábamos duda. Sin el timo ya no tenía sentido, y el criterio 6 pasa a ser «Mira mi maleta», que duda entre la cinta y preparar.

### Lo que hemos probado en Colab con el cambio común

| Vuelta | Resultado |
|---|---|
| 1 · Las cuatro opciones nuevas, sumando los tokens de cada opción | **6 de 9** criterios y **1 de 5** a ciegas. Tira a carta y cinta y deja abajo a preparar y ninguna. «Preparar la maleta» da carta 0,61, y «Mira mi maleta» y «Do I have everything in my suitcase?» dan cinta 0,99 |
| 2 · Solo el primer token de cada opción | Las mismas seguridades que sumando. La suma no era el problema (§5, «Por qué solo el primer token») |
| 3 · Con diez ejemplos resueltos en la pregunta (few-shot) | **8 de 9** criterios y **3 de 5** a ciegas. Aciertan c1, c2, c3 (preparar 1,00), c4, c5, c7, c10, libre_1, libre_3 (preparar 0,999) y libre_5 (carta 0,87). Cada ejemplo deja su respuesta en `salidas/` y ninguno tiene error de voz |

**Límite conocido, c6.** «Mira mi maleta» da cinta con 1,00 en vez de duda. Lo damos por bueno así. Un LLM pequeño puede equivocarse con mucha seguridad, y para eso Unlost tiene umbral, duda y registro. El umbral solo frena los errores con poca seguridad, así que este pasa, pero queda apuntado con sus números. Se arreglaría mirando la foto (en el aeropuerto o encima de la cama), y eso va en las ramas. Una posible causa, que no hemos comprobado, es el ejemplo resuelto «I'm at baggage claim, can you spot my bag?», que también pide mirar una maleta y es cinta. No probamos Qwen2.5-3B ni cambiamos los ejemplos para que pase c6, porque sería ajustar la pregunta a lo que se evalúa.

**Las frases que no son para Unlost dudan.** libre_2 («Me están choriendo») da carta 0,52 y cinta 0,36, y libre_4 («¿Eres del Barça o del Madrid?») da preparar 0,62. Las dos esperaban ninguna y salen duda. Unlost no hace nada por su cuenta, pregunta, que es el fallo seguro.

Quedan 13 días hasta la entrega y las cuatro funcionalidades están por hacer. La base es lo que permite hacerlas rápido, pero no cuenta como ninguna de ellas.

---

## 7. Cómo estudiarlo (antes de la defensa)

Unas dos horas. El objetivo es poder explicar con tus palabras qué hace cada pieza y por qué está así.

### Paso 1 · Prepara el entorno (10 min)

Nikolas, primero acepta la invitación al repo en GitHub. Después, los dos igual.

```bash
git clone https://github.com/ra-and5/unlost.git   # Rares ya lo tiene en ~/Proyectos/unlost
cd unlost
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -v        # tienen que salir 55 passed
git log --oneline                     # la historia del proyecto, una tarea por commit
```

### Paso 2 · Lee el qué (20 min)

1. Las secciones 1 a 3 de esta guía.
2. `openspec/changes/archive/2026-12-04-base-unlost/proposal.md` (qué y por qué).
3. `openspec/changes/archive/2026-12-04-base-unlost/specs/eleccion-funcionalidad/spec.md`, que tiene los criterios 1 a 6 escritos como escenarios.

### Paso 3 · Lee el código en orden (40 min)

Con la sección 5 al lado, en este orden. De cada archivo, contesta tres preguntas. **¿Qué entra? ¿Qué sale? ¿Qué decide?**

1. `unlost/perfil.py`
2. `unlost/registro.py`
3. `unlost/voz.py`
4. `unlost/clasificador.py`, empieza por `decidir` (abajo del todo) y deja `logprobs_llm` para el final
5. `unlost/asistente.py`

Después, abre `tests/test_asistente.py` y busca el test de cada criterio.

### Paso 4 · Rómpelo a propósito (15 min)

Es la mejor forma de entender qué protege cada test.

```bash
# En unlost/clasificador.py cambia UMBRAL = 0.7 por UMBRAL = 0.95 y ejecuta
.venv/bin/python -m pytest -v
# Mira qué tests fallan y por qué. Después deshaz el cambio
git checkout unlost/clasificador.py
```

Prueba también a cambiar una frase de `MENSAJES` o a quitar `language=idioma` en `voz.py`.

### Paso 5 · Practica las respuestas en voz alta (20 min)

Preguntas que puede hacer el profesor, y la idea de la respuesta.

| Pregunta | Respuesta corta |
|---|---|
| ¿Dónde está la lógica del medio? | En decidir qué pide el viajero. El LLM da un porcentaje a cada opción y nuestro código decide con un umbral. Si no está claro, pregunta en vez de adivinar |
| ¿Por qué no palabras clave? | No generalizan a otras formas de pedirlo, a otros idiomas ni a las erratas de Whisper |
| ¿Cómo sacas la seguridad del LLM? | No le dejo escribir. Miro la probabilidad que da al primer token de cada palabra (carta, cinta, control, donde, ninguna) y las paso a porcentajes con softmax. Solo el primero, porque da lo mismo que sumarlos todos y basta con una pasada del modelo |
| ¿Cómo distingue la cinta del control? | Por dónde está el viajero según la pregunta al LLM (esperando el equipaje en la cinta o en el control de seguridad con la bandeja), no por palabras sueltas. Si la frase vale para las dos, pregunta |
| ¿Y si el LLM se equivoca? | Si duda, el umbral lo convierte en una pregunta al viajero. Y todo queda en el registro con sus números |
| ¿Por qué umbral 0,7? | Lo ajustamos con datos. Con 0,5, «¿Eres del Barça o del Madrid?» salía carta con 0,504, y el acierto más flojo daba 0,81 |
| ¿Por qué Whisper con idioma? | Sin idioma transcribió español como hebreo. El idioma sale del perfil |
| ¿Cómo sabes que generaliza? | Funciona igual en inglés (criterio 4) y no depende de frases exactas. Con dos perfiles muy distintos salen respuestas distintas |
| ¿Cómo lo habéis probado? | La lógica con tests y modelos de mentira, y los modelos reales en Colab con audios grabados |
| ¿Por qué `.py` y no el notebook directamente? | Para tener tests e historial legible. Un script genera el notebook a partir del código |

### Paso 6 · Lleva las dudas al profesor (10 min)

Lo que conviene preguntarle en la S3 (10/12) o en una tutoría. La maleta y gTTS ya están contestados (§6).

1. ¿Hay **nota mínima por bloque** para que cuente la media?
2. ¿Le vale que el asistente **elija la funcionalidad por la frase** con un LLM pequeño y un umbral? ¿Le parece bien **Qwen2.5-1.5B**?
3. ¿**Cuántos ejemplos** de entrada y salida quiere por funcionalidad?
4. ¿La «**memoria**» del enunciado es el notebook o un documento aparte?
5. ¿La defensa es el **jueves 17/12**?
6. ¿Qué espera del **vídeo** para el extra, fotograma a fotograma o seguimiento de objetos?
7. ¿Cuánto pesa el bloque 3 en el **2.º parcial** y qué tipo de preguntas habrá?

Lo que diga se apunta en el diario el mismo día.

---

## 8. Cómo seguir, paso a paso

### Hecho · Cerrar el cambio común y abrir las ramas

- ✅ La base, probada en Colab y archivada en `openspec/specs/`, que es la guía de estudio de lo que Unlost ya hace.
- ✅ El cambio común (`cuatro-funcionalidades`), hecho con tests, probado en Colab en tres vueltas y archivado el 07/12. Sus specs ya están en `openspec/specs/`.
- ✅ `f1-carta` abierta desde `main` el 07/12. Nikolas abre las suyas desde `main` igual.
- Para probar en Colab: abrir `entrega/unlost.ipynb`, poner la GPU T4, **Ejecutar todo** y subir los `.wav` de `ejemplos/` cuando los pida. Si algo falla, se arregla en el `.py`, con su test, y se vuelve a generar el notebook. **Nunca** se arregla en Colab.

### Después · Una funcionalidad cada vez

Cada funcionalidad sigue el mismo ciclo que la base.

1. **En el diario**, escribir su historia con criterios de aceptación (como la «Historia 1 · La base»). Qué ve, qué oye, qué decide y qué contesta, con ejemplos concretos y casos de «no lo sé».
2. **En el repo**, hacer la propuesta de OpenSpec a partir de esa historia y revisar el design, sobre todo su lista de supuestos.
3. **Construir** una tarea cada vez, con su test y su commit.
4. **Probar en Colab** con fotos y audios de verdad.
5. **Archivar** el cambio.

### Calendario propuesto

| Días | Qué |
|---|---|
| 03/12 | ✅ Base enseñada al profesor (S2). Seguimientos S1 y S2 enviados |
| 04/12 a 05/12 | Elegir y repartir las cuatro funcionalidades (tutoría si hace falta) y el cambio común del clasificador |
| 05/12 a 09/12 | Cada uno, su **primera** funcionalidad en su rama |
| 10/12 (S3) | Enseñar lo que haya al otro profesor y subir el **seguimiento S3** |
| 10/12 a 13/12 | Cada uno, su **segunda** funcionalidad, y el vídeo |
| 14/12 a 15/12 | Notebook final ejecutado en Colab, código limpio y corto, **montar el comprimido** (notebook, ejemplos de entrada y salida y seguimiento final), ensayar la defensa |
| 16/12 | **Entregar** en Moodle antes de las 23:59 |

### Reglas que no se saltan

- Cada tarea, su test y su commit. Nada se marca como hecho sin un test que pase o una salida que lo demuestre.
- El notebook no se edita a mano.
- Las cuentas y las reglas las hace el código. El LLM interpreta y explica, pero no decide solo.
- El código, lo más corto y simple posible, para poder defenderlo y encontrar cada cosa rápido. El profesor avisó el 07/12 de que el código largo generado por IA se nota.
- Si falta un dato o la confianza es baja, Unlost lo dice en vez de inventar.
- Lo mínimo que cumpla los criterios. Nada que no pida la historia.

---

## 9. Glosario

| Palabra | Qué es |
|---|---|
| **LLM** | Modelo de lenguaje grande. Aquí, uno pequeño (Qwen2.5-1.5B) que corre en Colab |
| **Log-probabilidad** | Cuánto espera el modelo una palabra. Cuanto más cerca de 0, más la espera |
| **Softmax** | Convierte puntuaciones en porcentajes que suman 100 % |
| **Umbral** | Lo mínimo que tiene que tener la opción ganadora para fiarse de ella (0,7) |
| **Whisper** | Modelo que pasa voz a texto |
| **gTTS** | Servicio de Google que pasa texto a voz |
| **Test** | Código que comprueba que otro código hace lo que debe. Se ejecutan con `pytest` |
| **Modelo de mentira** | Función que hace de modelo en los tests y devuelve una respuesta fija |
| **JSONL** | Archivo de texto con un JSON por línea |
| **Commit** | Un cambio guardado en git, con un mensaje que dice qué y por qué |
| **OpenSpec** | Herramienta para planificar cada cambio (propuesta, specs, design y tareas) antes de programarlo |
| **Spec** | Lo que el sistema tiene que hacer, escrito como escenarios «cuando pasa X, entonces Y» |
| **Criterio de aceptación** | Una condición concreta que tiene que cumplirse para dar la historia por buena |
