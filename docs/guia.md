# Guía de Unlost

Para los dos. Qué hace Unlost, por qué está así, cómo estudiarlo y qué queda. Al día el 14/12/2026. Unlost tiene tres funcionalidades (la carta, ¿dónde estoy? y el control), cada una probada en Colab con su cuaderno. La carta dibuja el plato que elijas y ¿dónde estoy? acepta vídeo. Lo que queda hasta la entrega está en la [sección 8](#8-lo-que-queda-hasta-la-entrega). El porqué de cada decisión y las pruebas que salieron mal están en [`decisiones.md`](decisiones.md).

## Índice

1. [Unlost en un minuto](#1-unlost-en-un-minuto)
2. [Lo que pide la práctica](#2-lo-que-pide-la-práctica)
3. [Cómo trabajamos y por qué](#3-cómo-trabajamos-y-por-qué)
4. [Qué hay en el repo](#4-qué-hay-en-el-repo)
5. [Cómo funciona, pieza a pieza](#5-cómo-funciona-pieza-a-pieza)
6. [Dónde estamos](#6-dónde-estamos-1412)
7. [Cómo estudiarlo (antes de la defensa)](#7-cómo-estudiarlo-antes-de-la-defensa)
8. [Lo que queda hasta la entrega](#8-lo-que-queda-hasta-la-entrega)
9. [Glosario](#9-glosario)

---

## 1. Unlost en un minuto

Unlost es un asistente de viaje para gafas de realidad aumentada. Las gafas le pasan **una imagen** (lo que ves) y **un audio** (lo que pides), y Unlost contesta **por voz** y con **la imagen marcada**. Conoce tu **perfil** (idioma, moneda, alergias, dieta, presupuesto, viaje) y adapta cada respuesta a ti.

Tiene **tres funcionalidades**. La cuarta, la cinta, salió tras la S3 (10/12) porque el profesor prefiere tres muy distintas y bien hechas.

| Funcionalidad | Ejemplo | Modelo principal |
|---|---|---|
| **La carta sin sustos** | Miras una carta en otro idioma y te marca cada plato en verde, amarillo o rojo según tus alergias, tu dieta y tu presupuesto | Qwen3-VL lee la foto + reglas en código. SD 3.5 Medium dibuja el plato verde que elijas por su número |
| **El control de seguridad** | Miras la bandeja al dejarla en el escáner y al recogerla, y te dice si falta algo | OWLv2 (dónde hay objetos), CLIP (qué es cada uno) y DINOv2 (si es el mismo antes y después) |
| **¿Dónde estoy?** | Haces una foto de lo que tienes delante y te dice la ciudad y el barrio en un mapa, sin GPS. Sustituye al álbum del viaje desde el 08/12 | GeoCLIP, con una foto o con un vídeo corto, fotograma a fotograma |

**Las tres están en `main`**, probadas en Colab. Debajo de todas está **la base**, que oye, decide qué pides, contesta y lo apunta todo.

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

- **La bóveda (Obsidian)** es donde se piensa. Enunciado, lo que dijo el profesor, el diario con cada decisión y la idea.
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

El detalle de cada decisión (alternativas, riesgos y supuestos) está en el `design.md` de su cambio. Para la presentación y la defensa hay un archivo común, `docs/decisiones.md`, con una fila por decisión: fecha, qué se decidió, por qué, lo que aprendimos y el enlace a su `design.md`. Las pruebas que salieron mal también entran. **Al unir cada rama a `main`, se resumen ahí sus decisiones**, en la sección de su cambio.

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
│   ├── lectura_carta.py        lee la foto con Qwen3-VL y decide lo que dice cada plato (números del reglamento, dieta, cajas)
│   ├── plato.py                el plato verde que elige el viajero por su número, dibujado con SD 3.5 Medium
│   ├── imagen.py               pintar los recuadros de la foto de salida
│   ├── donde.py                ¿dónde estoy?: GeoCLIP, la duda por distancia, Nominatim y el mapa
│   ├── owl.py                  OWLv2, dónde hay objetos en la foto (lo usa el control)
│   ├── vectores.py             CLIP y DINOv2, una lista de números por imagen para compararlas
│   ├── control.py              el control: emparejar la bandeja de antes y la de después, colores y frases
│   └── asistente.py            junta todo en una sola función, atender()
├── tests/                      un archivo de tests por archivo de unlost/
├── scripts/exportar_notebook.py  genera el cuaderno de entrega y los cuadernos por partes
├── scripts/partes/             una pieza por parte (base, carta, donde, control), lo común y la portada
├── ejemplos/                   una carpeta por cuaderno (1-base, 2-carta, 3-donde, 4-control) con sus audios, fotos y vídeo, y los JSON: ejemplos.json (con su frase), libres.json (prueba a ciegas), carta.json, donde.json y control.json
├── entrega/unlost.ipynb        el notebook que se entrega (generado; las salidas se ponen en la ejecución definitiva)
├── cuadernos/                  1-base, 2-carta, 3-donde y 4-control para probar cada parte (generados), y comparar_modelos.ipynb y comparar_plato.ipynb (las comparaciones de modelos, ya hechas)
├── salidas/                    la respuesta hablada de cada petición, con el nombre de su audio (se genera, no se sube)
├── openspec/
│   ├── config.yaml             contexto y reglas del proyecto
│   ├── specs/                  lo que Unlost ya hace, una carpeta por capacidad
│   └── changes/                lo que se está construyendo, y en archive/ lo ya terminado
├── docs/guia.md                esta guía
├── docs/decisiones.md          una fila por decisión, para la presentación
├── docs/diagrama.html y .png   el diagrama del proyecto entero, para la presentación
├── docs/entrega/               las imágenes del cuaderno de entrega, con el HTML de sus dos diagramas (arquitectura y openspec)
├── docs/cuadricula.png         los 7 platos dibujados por los tres modelos de difusión (resultados.json, sus tiempos)
├── requirements-dev.txt        lo que hace falta en el portátil (solo pytest)
└── pytest.ini                  configuración de los tests
```

---

## 5. Cómo funciona, pieza a pieza

### La historia que cumple

> Como viajero, quiero que Unlost entienda qué le pido para no tener que buscar cada función ni hablarle con palabras exactas.

Tiene 10 criterios de aceptación (están en `openspec/specs/`). En resumen, que Unlost elija bien entre la carta, el control de seguridad y dónde estoy, también en inglés, que diga «eso no lo sé hacer» cuando no toca, que pregunte cuando la frase vale para dos cosas, que oiga y hable en tu idioma y que deje registro de todo.

### El recorrido de una petición

```
 audio de Lucía ─► transcribir ─► puntuar ─► decidir ─► mensaje ─► hablar ─► registrar
 "¿qué puedo       (Whisper,      (el LLM    (umbral)   (frase     (gTTS,    (una línea en
  comer aquí?"      en español)    da %)                 fija)      salidas/)  registro.jsonl)
```

Todo eso lo hace una sola función, `atender(audio, perfil, imagen=None)`, en `asistente.py`. `imagen` es la ruta de lo que ven las gafas, una foto o un vídeo. La base no la abre: se la pasa a la funcionalidad elegida (`ver_carta`, `ver_donde` o `ver_bandeja`), y si la funcionalidad la necesita y no llega, pide verla.

### Unlost entero, en un diagrama

```mermaid
flowchart LR
    A["Audio del viajero"]
    F["Foto o vídeo<br/>de lo que ve"]
    P["Perfil<br/>idioma, moneda, alergias,<br/>dieta, presupuesto"]

    subgraph base["La base: entender qué pide"]
        direction TB
        W["Whisper small<br/>voz a texto, con el idioma del perfil"]
        Q["Qwen2.5-1.5B<br/>un porcentaje por opción"]
        U{"Código<br/>¿la primera llega a 0,7?"}
        W --> Q --> U
    end

    subgraph funcs["Las funcionalidades: el modelo mira, el código decide"]
        direction TB
        C["<b>La carta</b><br/>Qwen3-VL-4B copia platos, precios y números<br/>→ código: reglamento UE + perfil = color"]
        G["<b>¿Dónde estoy?</b><br/>GeoCLIP da 3 puntos<br/>→ código: a más de 25 km, duda<br/>→ Nominatim pone el nombre"]
        K["<b>El control</b><br/>OWLv2 → CLIP → DINOv2<br/>→ código: verde desde 0,45, rojo bajo 0,35"]
    end

    D["Pregunta al viajero<br/>o «eso no lo sé hacer»"]
    I["Imagen marcada<br/>recuadros de color o mapa"]
    V["Frase escrita por nosotros<br/>→ gTTS"]
    R[("registro.jsonl<br/>qué oyó, qué decidió y por qué")]

    A --> W
    P --> base
    P --> funcs
    F --> funcs
    U -- "carta, donde<br/>o control" --> funcs
    U -- "no llega o ninguna" --> D
    funcs --> I
    funcs --> V
    D --> V
    V --> R
```

**Lo que se ve en el diagrama, con lo visto en clase.**

| Lo de clase | Dónde está en Unlost |
|---|---|
| El pipeline de un asistente de voz (U6): captura, ASR, comprensión de la orden, acción y TTS | Whisper es el ASR, Qwen2.5 hace la comprensión de la orden, el código elige la acción y gTTS es el TTS. Separar «el LLM interpreta» de «el código decide» es separar la comprensión de la acción |
| Whisper necesita el token de idioma (U6) | El idioma sale del perfil. Sin él, una frase en español salió en hebreo |
| Pedir confirmación cuando la confianza es baja, como Alexa (U6) | El umbral de 0,7: si no llega, Unlost pregunta en vez de actuar |
| La softmax reparte entre las opciones que le das y nunca dice «ninguna» (U6) | Por eso la lista del clasificador incluye `ninguna` |
| AR: información digital superpuesta a lo real, sin sustituirlo (U7) | Los recuadros, el mapa y la voz son una capa sobre lo que ve el viajero. No es MR, porque esa capa no interactúa con el mundo |
| HoloYolo (U7): vídeo egocéntrico → objeto → visualización | Es el mismo pipeline: lo que ven las gafas → OWLv2, GeoCLIP o Qwen3-VL → recuadros y voz. ¿Dónde estoy? con vídeo lo hace fotograma a fotograma, como HoloYolo |
| La IA da a la AR ojos (visión) y oídos (voz) (U7) | Ojos: Qwen3-VL, GeoCLIP, OWLv2, CLIP y DINOv2. Oídos: Whisper |
| Bioseñales (U8) | Unlost no las usa: medir el pulso o la emoción del viajero sin que lo pida sería intrusivo para un asistente de viaje |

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

**Paso 1, el LLM puntúa.** A un LLM pequeño (**Qwen2.5-1.5B-Instruct**) se le hace una pregunta cerrada, «¿qué pide el viajero? carta, control, donde o ninguna», con la frase del viajero. **No le dejamos escribir la respuesta.** Miramos cuánto espera el modelo el primer trozo (*token*) de cada una de las cuatro palabras como respuesta (eso es la *log-probabilidad*) y lo convertimos en porcentajes que suman 100 % (eso es el *softmax*).

**Por qué solo el primer token.** Al principio sumábamos los de toda la palabra. Para Qwen, `album`, otra opción de entonces, es un token y `preparar` eran tres (`pre`, `par`, `ar`), y tras la primera prueba en Colab del 06/12 pensamos que la suma castigaba a las palabras largas. La segunda vuelta lo desmintió. Sumando y con el primer token salieron las mismas seguridades, así que la suma no castigaba a las largas y el fallo venía de otro sitio. Nos quedamos con el primer token porque es más simple. Basta con una sola pasada del modelo en vez de una por opción. Las cuatro opciones empiezan por tokens distintos (`cart`, `control`, `don`, `ning`), así que el primero basta para distinguirlas, y el código avisa si un día dos empiezan igual.

**Ejemplos resueltos (few-shot).** La pregunta lleva ocho frases ya resueltas, dos por opción (una en español y otra en inglés), que están en `EJEMPLOS_PREGUNTA`. Enseñan al modelo la frontera que más fallaba. «¿Dónde puedo cenar cerca del hotel?» es ninguna y «¿Cuál de estos platos no lleva lactosa?» es carta, aunque las dos hablen de comer. Ninguna es una frase de la demo ni de la prueba a ciegas, y un test lo comprueba, porque si no le estaríamos dando al modelo la respuesta de lo que evaluamos.

```
"¿qué puedo comer aquí?"  →  carta 92 %   control 3 %   donde 3 %   ninguna 2 %
```

**Por qué esas palabras.** El LLM puntúa la palabra de cada opción, así que cada una es corta y distinta. `control` es un solo token y no empieza como ninguna otra. Hasta el 10/12 había también `cinta`, y la pregunta la separaba del control por dónde estás en el aeropuerto. Sin la cinta, «¿Ya sale mi maleta?» (criterio 2) y «Mira mi maleta» (criterio 6) son cosas que Unlost no hace y tienen que salir ninguna.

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
| Si no | Elige la primera, que puede ser **carta, control, donde o ninguna** | carta 90 % |

**Por qué el umbral es 0,7.** Se ajustó con datos en Colab. Empezó en 0,5, y en la prueba a ciegas «¿Eres del Barça o del Madrid?» salió carta con 0,504, cuando el acierto más flojo dio 0,81. Con 0,7 pasan todos los aciertos y se frena ese caso. Antes había también un margen, lo mínimo que la primera tenía que sacarle a la segunda, pero con un umbral de 0,7 no decidía nada (los porcentajes suman 1) y se quitó.

**Lo que dice Unlost** son frases escritas a mano en español y en inglés, no las redacta el LLM.

| Caso | Lo que dice (Lucía) |
|---|---|
| Ninguna | «Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, mirar que no te dejes nada en la bandeja del control y decirte dónde estás.» |
| Duda entre dos funcionalidades | «No estoy seguro de lo que me pides. ¿Quieres que mire si está todo en tu bandeja o que mire qué puedes comer?» |
| Duda entre una funcionalidad y «ninguna» | «No estoy seguro de lo que me pides. ¿Quieres que te diga dónde estás?» Solo ofrece la que tiene sentido, no una tercera que casi no puntúa |

### `registro.py`, dejar rastro de todo

Cada petición añade una línea a `registro.jsonl`.

```json
{"fecha": "2026-12-06T18:20:05", "audio": "ejemplos/c5_que_tiempo_hace.wav", "imagen": null,
 "oido": "¿Qué tiempo hace mañana?", "idioma": "es", "eleccion": "ninguna",
 "seguridades": {"carta": 0.05, "control": 0.05, "donde": 0.05, "ninguna": 0.85},
 "modelos": {"transcripcion": "whisper-small", "clasificacion": "Qwen/Qwen2.5-1.5B-Instruct", "voz": "gTTS"},
 "motivo": "ninguna con 0.85, por encima del umbral 0.7",
 "respuesta": "Eso no lo sé hacer. ...", "audio_respuesta": "salidas/c5_que_tiempo_hace.mp3", "error_voz": null}
```

**Por qué.** En la defensa se puede enseñar **por qué** Unlost eligió lo que eligió, con números. Y los tests pueden leerlo para comprobar que todo pasó como debía.

Si gTTS falla (por ejemplo, sin internet), Unlost devuelve igualmente la respuesta escrita, deja `audio_respuesta` vacío y apunta el error en `error_voz`.

### `asistente.py`, juntarlo todo

`atender(audio, perfil, imagen=None)` encadena las piezas y devuelve lo que oyó, lo que eligió, el texto y la ruta del audio de la respuesta en `salidas/`. Recibe los modelos como argumentos (por defecto, los de verdad) para que los tests puedan pasarle los de mentira.

### `scripts/exportar_notebook.py` y `scripts/partes/`, los cuadernos

Cada parte de Unlost tiene su pieza en `scripts/partes/` (`base.py`, `carta.py`, `donde.py` y `control.py`), con la misma forma. Dice qué instala además de lo común (`PAQUETES`), en qué carpeta de `ejemplos/` están sus archivos (`CARPETA`, con el nombre de su cuaderno) y cuáles necesita (`archivos`), y su parte del cuaderno (`entrega(raiz)`), con la forma del cuaderno de la asignatura: `## emoji Modelo – qué hace` → los ejemplos plegados → «Cómo llegamos», con una foto y el enlace a su cuaderno de `evidencias/` → las métricas y la línea que las lee. `comun.py` tiene lo que comparten todos y `general.py`, la portada (el pipeline, la entrada y la salida y la historia del proyecto).

Con esas piezas, el exportador genera dos cosas.

- **`entrega/unlost.ipynb`, el que se entrega.** Con la forma del cuaderno de la asignatura: portada con el pipeline, preparación, el código (plegado) y las cuatro partes, cada una con sus métricas. Sin anexos. Lo que no entra está ejecutado en `evidencias/`, y cada parte lo enlaza.
- **`cuadernos/1-base.ipynb` a `4-control.ipynb`, para trabajar.** Cada uno lleva todo el código (definirlo tarda segundos, porque los modelos se cargan al usarlos), pero instala y pide solo lo suyo, con su parte. El de la base no pide GPU.

Cada ejemplo es una celda que reproduce tu pregunta, enseña qué oyó y qué eligió («se esperaba carta»), reproduce la respuesta y debajo su línea de registro. La celda de los ejemplos comprueba los archivos que necesita ese cuaderno y pide, carpeta por carpeta, las que tienen alguno que falte. Cada carpeta se sube entera, con Ctrl+A. Los 5 audios que usan dos cuadernos (`c10` y `c14` en la base y en ¿dónde estoy?, `c3` y `c7` en la base y en el control) están en las dos carpetas, y un test comprueba que son copias idénticas.

La **prueba a ciegas** (en la parte de la base) son cinco audios de `ejemplos/libres.json` que no tienen la frase escrita en ningún sitio. Solo se sabe qué perfil habla y qué debería elegir Unlost, así que se comprueba si acierta con frases que no se usaron al programarlo.

### Los tests

Hay 474 (15/12), uno o varios por cada escenario de las specs. En `tests/test_asistente.py` hay un test por cada criterio de la historia (del 1 al 10), con Lucía y Tom, más uno de que dos peticiones no se pisan en `salidas/` y otro de que la imagen llega al registro. Los de la carta están en `test_cambio.py`, `test_carta.py`, `test_lectura_carta.py`, `test_imagen.py` y al final de `test_asistente.py`, con Qwen3-VL, LLM y cambio de mentira. `tests/carta_preparada_qwen.json` es lo que tiene que devolver Qwen3-VL con la carta preparada. Los del plato, en `test_plato.py`. Los de ¿dónde estoy? están en `test_donde.py` y los del control en `test_owl.py`, `test_vectores.py` y `test_control.py`. Los de los cuadernos, en `test_partes.py`, `test_exportar.py` y `test_cuadernos.py`.

### La carta sin sustos, pieza a pieza

> Como viajero que no entiende la carta de un restaurante, quiero mirarla con las gafas y preguntar «¿Qué puedo pedir?» para saber de un vistazo qué puedo comer, cuánto me cuesta en mi moneda y qué es típico del sitio, sin jugarme la salud.

Es la Historia 2 del diario, con 10 criterios. Están en `openspec/specs/carta/`.

**El recorrido.** Cuando el clasificador elige `carta` y llega una foto, `atender` llama a `ver_carta`:

```
 foto ─► Qwen3-VL ─► JSON ─► ¿vale? ─► qué dice ─► color ─► foto marcada + recomendación por voz
         (la foto    (platos, (algún    cada plato  (reglas   (salidas/<audio>_<foto>.jpg)
         entera)     precios, precio)   (números,   en código) + «Confírmalo con el camarero»
                     cajas)             dieta)
```

**1. El modelo copia** (`lectura_carta.py`, cambio `carta-qwen-vl`). Qwen3-VL-4B-Instruct mira la foto entera y devuelve un JSON con el idioma y la moneda de la carta y, por cada plato, el nombre, el precio, los alérgenos tal como están escritos, la descripción, si es vegetariano (sí, no o no dice) con el ingrediente que lo decide y su caja en la foto, de 0 a 1000. Si el precio está una vez por sección, lo repite en cada plato. Se carga en float16 (la T4 no tiene bfloat16) solo al pedir la carta y se libera al acabar, también si falla, porque ocupa unos 9 GB. Si la respuesta llega al máximo de 6.000 tokens y se corta, Unlost se queda con los platos que llegaron enteros y lo apunta. **Por qué.** Con fotos reales, EasyOCR mezclaba columnas, no llevaba el precio de la sección a cada plato, no leía las leyendas de 8 píxeles y pegaba a un plato palabras de otro. En la prueba en local del 09/12, Qwen3-VL sacó los 56 platos de Rione 13 con todos sus precios.

**2. ¿La foto vale?** Si el modelo falla, si su respuesta no es JSON o si no hay ningún plato con precio (un cartel del metro), Unlost dice que no ve una carta y pide otra. No se inventa platos.

**3. Los alérgenos, por los números del reglamento.** El código traduce cada número con la tabla fija de los 14 alérgenos del Reglamento (UE) 1169/2011 (1 gluten … 8 frutos de cáscara … 14 moluscos). No usa la leyenda de la foto. Lo que no es un número del 1 al 14 se ignora y queda en el registro («4pz», el número de piezas de una pizza).

| El plato | Lo que dice la carta |
|---|---|
| Con números y sin el de la alergia («3, 7» para el gluten) | No lo lleva, apto |
| Con números y con el de la alergia («1, 7») | Lo lleva, no apto |
| Sin ningún número válido | «No dice», gris, nunca verde |

**4. La dieta, con el ingrediente que la decide.** Si el modelo dice que un plato no es vegetariano, el ingrediente que nombra tiene que estar escrito en el nombre o en la descripción del plato. Si no está, el código no se fía y el plato sale gris (la parmigiana de Voglia di Pizza salía no vegetariana por un «Pollo» de otra línea). Si dice que sí es vegetariano, se acepta, porque no hay nada en el texto con qué comprobarlo. Es el error peligroso, porque Lucía comería carne, y por eso Unlost termina siempre pidiendo que se confirme con el camarero.

**5. El color, con reglas en código.** Primero la salud y después el precio.

| Color | Cuándo | Ejemplo con Lucía (celíaca, vegetariana, 15 €) |
|---|---|---|
| 🔴 Rojo | La carta dice que lleva algo que no puede comer | Carbonara, «guanciale» |
| ⚪ Gris con «?» | La carta no aclara un alérgeno o la dieta | Tagliatelle ai funghi, sin nada del gluten. Debajo, «Questo piatto contiene glutine?» |
| 🟢 Verde | Puede comerlo y no pasa de su presupuesto | Cacio e pepe, alérgenos «7», vegetariano, 12 € |
| 🟡 Amarillo | Puede comerlo pero se pasa | Risotto ai funghi, 18 € |

La pregunta al camarero sale de frases fijas en seis idiomas (y en inglés para los demás), porque afecta a la salud y no queremos que el LLM la traduzca mal.

**6. El precio en tu moneda** (`cambio.py`). Se pide el cambio del día a **Frankfurter** (tipos del Banco Central Europeo, gratis y sin clave, comprobado el 07/12). Si no responde, se usa una tabla fija con su fecha y Unlost sigue funcionando. El registro apunta si el cambio salió de la web o de la tabla. Se ve como «12 € ≈ 10,01 £». Tom tiene 12 £ por plato, unos 14,40 €, así que con la misma carta que Lucía le salen platos amarillos.

**7. La recomendación por voz** (`carta.py`). Los verdes salen numerados en la foto y en la voz. La voz dice **como mucho 3** y cuenta los demás («Hay 41 más en verde en la foto»), porque leer 44 platos por voz no lo escucha nadie (Tom con Rione 13, 13/12). Qwen solo responde cuáles son típicos de la cocina del país del idioma de la carta (it → italiana), y esos van primero, con «típico de Italia» o «a typical Italian dish». No se pregunta por el destino del perfil, porque a Tom, que va a Lisboa, le salió la amatriciana «typical of Lisboa» con una carta romana. Los demás van del más barato al más caro. Los tres llevan su porqué (vegetariano, sin gluten según la carta, el precio). Todo lo que se dice lo escribe el código, así que la voz nunca nombra un ingrediente (criterio 8). **Por qué así.** Al principio Qwen escribía una línea por plato y el código la filtraba (ingredientes, alérgenos, idioma, nombre repetido). Salieron «tonnarellis italianos con queso y pimienta» y «un plato típico de tonnarella», y en Colab casi todas acababan descartadas y la voz se callaba verdes. Con el recorte del código del 07/12, la frase pasó a escribirla el código.

> «Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €. Confírmalo con el camarero antes de pedir.»

**8. La foto marcada** (`imagen.py`). Un recuadro del color de cada plato, en la caja que da Qwen3-VL, con su número y su precio, o solo con «?» si es gris (la pregunta para el camarero va en la tarjeta de la respuesta, porque en la foto los rótulos largos se amontonaban), en `salidas/<nombre del audio>_<nombre de la foto>.jpg`, para que la misma pregunta con varias cartas no se pise. Un plato sin caja válida sale en la voz y en el registro, pero no se pinta. `imagen.py` no sabe nada de cartas, así que lo pueden usar las demás funcionalidades.

**9. El plato que eliges** (`plato.py`, cambio `carta-plato`). Al acabar, Unlost pregunta si quieres ver alguno y guarda los verdes con su número (la pregunta pendiente). Si dices «el uno» o «the second one», el código saca el número de lo que oyó Whisper, sin pasar por el clasificador, y **SD 3.5 Medium** dibuja ese plato con su nombre y su descripción, sin los números de alérgenos, y con la franja «Imagen orientativa». La imagen nunca cambia un color ni dice nada de alérgenos. **Por qué SD 3.5.** Se compararon SD-Turbo, SDXL-Turbo y SD 3.5 Medium con los 7 platos de la carta preparada (`cuadernos/comparar_plato.ipynb`, `docs/cuadricula.png`). Es el único que reconoció los 7 y no pintó nada que la carta no dice. Tarda 15 s por imagen frente a menos de 1 s de los Turbo, pero solo se dibuja el plato que eliges. Va sin el codificador T5, que no cabe en la RAM de Colab gratis. **Por qué no una opción más en el clasificador.** «El 3» no significa nada sin la pregunta de antes, y una quinta opción en el modelo de 1,5B lo empeoraría.

**En el notebook** (`ejemplos/carta.json`). La carta preparada (`carta_preparada.png`, hecha por nosotros para que salgan los cuatro colores) con Lucía y con Tom, y debajo `ver_ejemplo` compara plato a plato el color que sale con el esperado (✓ o ✗). Después, el plato que eligen («El uno» y «The second one»). Antes de los ejemplos, «Cómo llegamos aquí»: EasyOCR, Qwen 1.5B, 3B y 7B, y el paso a Qwen3-VL, con capturas, y la cuadrícula de los platos. Luego las cartas reales de Roma (Rione 13 con Tom, Da Enzo, Voglia di Pizza y Mama Eat), sin colores esperados, y el cartel del metro del criterio 9. Las medidas: el acierto de colores en la carta preparada (6 de 7) y una tabla por carta con sus platos, colores y tiempo.

**Lo que no hace.** No sabe si un plato lleva un alérgeno cuando la carta no lo dice. No ve que a un plato le falta un número (en Rione 13 a La gialla le faltó el 8, y a Tom le saldría verde). No lee los alérgenos escritos con palabras («contiene glutine»), solo los números, ni una carta que cambie el orden del reglamento. No comprueba el «sí» vegetariano del modelo. A veces coloca la caja de un plato una fila más arriba. No lee la carta en voz alta sin foto y no elige restaurante.

### ¿Dónde estoy?, pieza a pieza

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

**2. ¿Se fía? Por la distancia, no por la probabilidad** (`duda`). La probabilidad del primero sale siempre entre 0,006 y 0,012, porque GeoCLIP la reparte entre los 100.000 puntos, así que no dice nada. Lo que sí dice algo es si los 3 puntos caen juntos. Si alguno de los otros dos está a más de **25 km** del primero (fórmula del haversine), Unlost duda, dice que no está seguro y pide una foto de algo reconocible, sin nombrar ningún sitio. 25 km es el tamaño de un área metropolitana. Con 10 dudaría dentro de la misma ciudad, y con 50 dejaría pasar Madrid y Alcalá, que están a 30 km. En Colab (08/12) la duda no saltó en ninguna foto, porque los 3 puntos salen siempre juntos, y los 25 km no se tocaron.

**3. Del punto al nombre, con Nominatim** (`nombre_del_punto`). Es el buscador de OpenStreetMap. Se le pasan las coordenadas y el idioma del perfil y devuelve la ciudad y el barrio («Roma» y «Pigna» para Lucía, «Rome» para Tom). «Cerca de» es el barrio y nunca el monumento, porque GeoCLIP se equivoca en uno o dos km y decir el sitio más cercano sonaría preciso y sería falso. Si Nominatim falla, Unlost dice «Estás aquí.» con el mapa, y el registro apunta por qué. **Por qué sin reserva sin conexión.** Se pensó en `reverse_geocoder` para decir al menos la ciudad sin red, y se quitó, porque la voz con gTTS también necesita internet y sin red Unlost no habla igualmente. Era una dependencia y un camino de código más para nada. **Por qué no Qwen.** Se inventaría qué hay en esas coordenadas, y el LLM no decide.

**4. La frase y el mapa.** La frase es una plantilla del idioma, no de cada sitio («Estás en {ciudad}, cerca de {zona}.»), y un test comprueba que `donde.py` no nombra ninguna ciudad ni monumento (criterio 6). El mapa lo pinta `staticmap` con el fondo de OpenStreetMap y los 3 puntos, el primero en rojo y encima. Sale también cuando duda, para que se vea por qué. Si no se puede pintar, la voz sale igual.

**5. Con vídeo** (cambio `donde-video`). Se saca un fotograma por segundo, como mucho 10, y GeoCLIP da el punto más probable de cada uno. El centro es el fotograma que tiene más puntos a 25 km o menos. Si coinciden **más de la mitad**, Unlost habla de ese centro. Si no, duda. No se hace la media de los puntos, porque entre dos ciudades lejanas caería en el mar.

**6. El registro** gana un bloque `donde` con los 3 puntos y su probabilidad, la distancia mayor, si dudó y por qué, la ciudad y la zona o por qué no hay nombre, y el mapa o por qué no lo hay (criterio 7).

**En el notebook** (`ejemplos/donde.json`). Siete fotos y dos vídeos, cada uno con su autor y su licencia. El Panteón, Trevi y el Vicolo del Cedro (un callejón de Trastevere, el criterio 4) con Lucía, el tranvía 28 en Alfama con Tom, y tres sitios nuestros que no están en internet: una azotea de Callao en Madrid, la ladera de Tâmpa en Brașov y el castillo de San Fernando (Alicante), con una foto y con un giro en vídeo desde el mismo sitio cortado en dos mitades (pinos y cielo, y la ciudad y el mar). `ver_ejemplo` enseña la foto, el mapa y a cuántos km del sitio real cae el punto. Las coordenadas reales solo las usa el cuaderno, Unlost no las conoce. Las medidas: el error en km de cada foto y cuántas aciertan, dudan o fallan (Panteón 0,6 km, Callao 0,2, castillo 1,0, Vicolo 0,3, Trevi 2,2; Brașov cae en Lecco sin dudar).

**Lo que no hace** (los límites del cuaderno, criterio 5). Acierta la zona y no la calle. Con un sitio genérico se pierde, y si los 3 puntos caen juntos en otro sitio lo dice sin dudar, porque la regla de los 25 km no puede cazar un error seguro. Las fotos famosas pueden estar en el entrenamiento de GeoCLIP, y acertarlas puede ser memoria, por eso están las nuestras. Los vídeos dudan: con fotogramas pequeños y movidos, GeoCLIP salta de una costa del Mediterráneo a otra, y tres vídeos más del centro de Alicante también dudaron (14/12). Dudar es el fallo seguro.

### El control de seguridad, pieza a pieza

> Como viajero que pasa el control de seguridad, quiero que Unlost mire mi bandeja al dejarla en el escáner y al recogerla para que me avise si me dejo algo.

Los criterios están en `openspec/specs/control/`. Las piezas son `owl.py` y `vectores.py` (los modelos), `control.py` (las reglas y las frases) y `ver_bandeja` en `asistente.py` (las junta, como `ver_carta`).

**El recorrido.** Cuando el clasificador elige `control` y llega una foto, `atender` llama a `ver_bandeja`. La primera foto guarda la bandeja y la segunda la compara.

```
 foto de antes   ─► OWLv2 ─► CLIP ─► DINOv2 ─► bandeja.json + «Veo en tu bandeja…»
 foto de después ─► OWLv2 ─► DINOv2 ─► emparejar uno a uno ─► verde, gris o rojo ─► «Te faltan…» o «Lo tienes todo»
```

**1. Dónde hay objetos, con OWLv2** (`owl.py`). Es un detector de vocabulario abierto: se le da una lista de textos («a leather wallet», «a bunch of keys») y devuelve cajas. El YOLO de la asignatura no tiene cartera, llaves ni cargador. Las cajas repetidas se limpian.

**2. Qué es cada objeto, con CLIP** (`vectores.py`). OWLv2 se equivoca de nombre (llamó «headphones» al cinturón), así que el nombre lo pone CLIP comparando el recorte con los textos.

**3. Si es el mismo antes y después, con DINOv2.** Cada recorte se convierte en una lista de números (un vector) y se mide cuánto se parecen. DINOv2 separaba mejor que CLIP (0,81 frente a 0,75), y OWLv2 daba casi 1 a las llaves también cuando no estaban.

**4. Emparejar y decidir, con reglas** (`control.py`). Primero las parejas más parecidas, uno a uno (si había dos móviles y vuelve uno, el otro falta). Verde desde **0,45**, rojo por debajo de **0,35** y gris en medio («compruébalo»). Los umbrales salen de la prueba en local: lo que estaba dio de 0,48 a 0,98 y lo que faltaba de 0,18 a 0,27. Un trozo rojo metido en un objeto verde pasa a gris, porque OWLv2 no corta igual las dos fotos. Mejor «comprueba el mando» que «lo tienes todo» por error.

**5. Lo que dice.** Frases fijas de `FRASES_CONTROL` en español y en inglés, cada objeto nombrado una vez con su peor estado, y el aviso de los líquidos si hay una botella. La foto se endereza (las del móvil salían tumbadas) y se marca en `salidas/`.

**En el notebook** (`ejemplos/control.json`). Dos parejas de fotos de una bandeja nuestra, lado a lado y con la tabla de parecidos (lo esperado frente a lo que sale en cada objeto). Pareja 1: antes nombra los 7 objetos y después dice «Te faltan las llaves y el mando del coche». Pareja 2: «Lo tienes todo», con las llaves y el mando justos (0,53 y 0,51).

**Lo que no hace.** Los umbrales salen de una sola bandeja. No sabe cuál de dos objetos iguales ha vuelto. Solo reconoce los objetos de su lista.

---

## 6. Dónde estamos (14/12)

| | Estado |
|---|---|
| La base y el clasificador | ✅ Sin la cinta, probada en Colab el 12/12 (7 de 10 criterios y 1 de 5 a ciegas) y en un portátil con GPU con WER, tiempos y matriz (WER 0 %, así que los fallos están en entender y no en oír) |
| **La carta sin sustos** | ✅ Con Qwen3-VL y el plato con SD 3.5, probada en Colab el 14/12. 6 de 7 en la carta preparada (los Carciofi alla giudia en gris, como límite) y los dos platos elegidos dibujados |
| **¿Dónde estoy?** | ✅ Probada en Colab el 14/12. Acierta la zona en cinco fotos, de 0,2 a 2,2 km. Brașov cae en Italia sin dudar y los vídeos dudan, como límites |
| **El control de seguridad** | ✅ Probado en Colab el 14/12. Las dos parejas dan lo esperado. Los umbrales salen de una sola bandeja, como límite |
| El cuaderno de entrega | ✅ Rehecho con la forma del cuaderno de la asignatura (`cuaderno-clase`, 14/12). Falta la ejecución definitiva (sección 8) |
| OpenSpec | Sin cambios abiertos, salvo `cuaderno-final` |

**Límite de la maleta (12/12).** Sin la cinta, el modelo junta la maleta con el control. «¿Ya sale mi maleta?» (c2) sale control con 0,96, «Mira mi maleta» (c6) con 0,77 y libre_3 («Do I have everything in my suitcase?») con 0,99. Sin foto, Unlost solo pide mirar la bandeja. Se queda como límite y la pregunta no se toca, como se decidió al quitar la cinta. «Where am I?» sale duda (donde 0,63), que es el fallo seguro.

### Lo que dijo el profesor en la S2 (03/12)

| Parte | Lo que dijo |
|---|---|
| La base | Bien. Preguntó **cómo decide el LLM y dónde está el prompt**: hay que saber explicar `clasificador.py` sin mirar, porque en la defensa van a ir por ahí |
| La carta | Muy bien. OCR + traducción + afinidad con el perfil |
| ¿Me timan? | Se parece mucho a la carta (las dos son leer texto y razonar con el LLM). Se quitó |
| Detectar objetos | Vale con **un detector específico** (el YOLO normal no reconoce un cargador), no con el que nos dan |
| Ideas suyas | Algo con **aviones o aeropuertos** y sacarle partido a **CLIP**. Si se resuelve con metadatos o reglas es ingeniería, no IA: cada funcionalidad, su modelo |
| Vídeo | Las notas más altas serán de quien tenga vídeo |
| Código | El generado con IA se nota: comprobaciones de sobra y archivos larguísimos. **Lo justo**, ordenado y que sepamos llegar rápido a cada cosa. Al final, una versión limpia |
| Pareja | Cada uno una funcionalidad en paralelo, y los dos entendiéndolo todo |

### Lo que dijo el profesor en la S3 (10/12)

No fue Javier, sino el otro profesor. Le pareció un trabajo serio e interesante, y no quitará nota por las limitaciones.

| Tema | Lo que dijo |
|---|---|
| Funcionalidades | **Tres muy diferenciadas**, con modelos de tipos distintos. Prefiere tres que funcionen muy bien antes que cuatro o más regulares |
| Todo es visión | Casi todo lo nuestro es visión. Otros grupos han usado audio, profundidad o 3D |
| La carta | Es un LLM con *prompting*. Le añadiría **un modelo pequeño que haga algo extra**, por ejemplo **generar la imagen del plato** a partir de la carta. Algo sencillo, sin complicarse |
| La cinta | Si es una extensión del control, **combinarla con el control** y simplificar, o **quitarla** y mejorar la carta. Si ya está hecha y vale, se puede dejar |
| Memoria de la T4 | No será exigente: que funcione, cargando y soltando modelos si hace falta |
| El notebook | Una **parte principal** con las funcionalidades y al final **anexos organizados** con los modelos probados y por qué se eligió cada uno, con enlaces a sus celdas. Lo usará para corregir y revisar el código, así que tiene que estar todo |
| Qué valora | Que probemos y decidamos con criterio. Preguntará «¿por qué este y no otro?» |
| Defensa | Primero la aplicación y por qué la hicimos así. Después, las limitaciones y lo que se probó. Los dos tenemos que saberlo todo. Según otros compañeros, será una corrección con preguntas, no una presentación |

---

## 7. Cómo estudiarlo (antes de la defensa)

Unas dos horas. El objetivo es poder explicar con tus palabras qué hace cada pieza y por qué está así.

### Paso 1 · Prepara el entorno (10 min)

Primero, acepta la invitación al repo en GitHub si aún no la tienes.

```bash
git clone https://github.com/ra-and5/unlost.git
cd unlost
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -v        # tienen que salir 474 passed (15/12)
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
5. `unlost/asistente.py`, solo `atender`
6. La carta: `unlost/lectura_carta.py`, `unlost/carta.py`, `unlost/cambio.py`, `unlost/imagen.py` y `unlost/plato.py`
7. ¿Dónde estoy?: `unlost/donde.py` y `ver_donde` en `asistente.py`
8. El control: `unlost/owl.py`, `unlost/vectores.py`, `unlost/control.py` y `ver_bandeja` en `asistente.py`

De las funcionalidades, lo que más preguntan es **qué decide el modelo y qué decide el código**. En las tres, el modelo mira (lee la carta, da 3 puntos en el mapa o dice dónde hay objetos) y el código decide (el color, la duda y el estado) con reglas y umbrales. Lo que Unlost dice son frases fijas (`MENSAJES`, `FRASES`, `PREGUNTAS_CAMARERO`, `FRASES_DONDE`, `FRASES_CONTROL`, `FRASES_PLATO`). La única línea que viene del modelo es «típico de…» en la carta.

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
| ¿Cómo sacas la seguridad del LLM? | No le dejo escribir. Miro la probabilidad que da al primer token de cada palabra (carta, control, donde, ninguna) y las paso a porcentajes con softmax. Solo el primero, porque da lo mismo que sumarlos todos y basta con una pasada del modelo |
| ¿Por qué quitasteis la cinta? | El profesor de la S3 prefería tres funcionalidades muy distintas y bien hechas, y la cinta era otra vez OWLv2 + CLIP, como el control. El vídeo pasó a ¿dónde estoy? |
| ¿Y si el LLM se equivoca? | Si duda, el umbral lo convierte en una pregunta al viajero. Y todo queda en el registro con sus números |
| ¿Por qué umbral 0,7? | Lo ajustamos con datos. Con 0,5, «¿Eres del Barça o del Madrid?» salía carta con 0,504, y el acierto más flojo daba 0,81 |
| ¿Por qué Whisper con idioma? | Sin idioma transcribió español como hebreo. El idioma sale del perfil |
| ¿Cómo sabes que generaliza? | Funciona igual en inglés (criterio 4) y no depende de frases exactas. Con dos perfiles muy distintos salen respuestas distintas |
| ¿Cómo lo habéis probado? | La lógica con tests y modelos de mentira, y los modelos reales en Colab con audios grabados |
| ¿Por qué `.py` y no el notebook directamente? | Para tener tests e historial legible. Un script genera el notebook a partir del código |

### Paso 6 · Lleva las dudas al profesor (10 min)

Es la única lista de preguntas para el profesor. Lo que conteste se apunta el mismo día y se tacha aquí.

1. ~~¿**Cuántos ejemplos** de entrada y salida quiere por funcionalidad, y cuánto código en el notebook final?~~ Una parte principal con unos cuantos ejemplos y, al final, anexos con todo lo probado (S3, 10/12). Lo probado va al final, pero dentro de cada parte («Cómo llegamos aquí»), sin anexos (14/12).
2. ~~¿La «**memoria**» del enunciado es el notebook o un documento aparte?~~ El notebook (S3, 10/12).
3. ¿Qué espera del **vídeo** para el extra, fotograma a fotograma o seguimiento de objetos? Sin contestar. El vídeo va en ¿dónde estoy?, fotograma a fotograma.
4. ¿La defensa es el **jueves 17/12**? Moodle fija la entrega el 16/12 a las 23:59. Sin contestar.
5. ~~¿Le parece mejor usar **Qwen3-VL-4B también para elegir la funcionalidad**?~~ No será exigente con la memoria: que lo probemos si queremos (S3, 10/12). Sin contestar: ¿cómo ve que la seguridad de los alérgenos sea «el código traduce los números con la tabla europea y Unlost pide confirmarlo con el camarero»?
6. ~~¿Hay **nota mínima por bloque** para que cuente la media?~~ Cree que un 50 % (S3, 10/12).
7. ¿Cuánto pesa el bloque 3 en el **2.º parcial** (¿el 20/01/2027, tipo test?) y qué tipo de preguntas habrá? Sin contestar.

Lo que diga se apunta en el diario el mismo día.

---

## 8. Lo que queda hasta la entrega

### Lo que dijo el profesor y cómo lo aplicamos

| Lo que dijo (S3, 10/12) | Qué hicimos | Dónde |
|---|---|---|
| Tres funcionalidades muy distintas y bien hechas, mejor que cuatro regulares | **Fuera la cinta.** El clasificador elige entre carta, control, donde o ninguna | ✅ `quitar-cinta` (12/12) |
| La carta es un LLM con *prompting*: un modelo pequeño extra, por ejemplo generar la imagen del plato | **SD 3.5 Medium dibuja el plato verde que elige el viajero**, como «imagen orientativa». Nunca decide nada de alérgenos | ✅ `carta-plato` (12/12) |
| (Javier, S2) Las notas más altas, para quien tenga vídeo | **¿Dónde estoy? con vídeo**, fotograma a fotograma. Si no coinciden más de la mitad, duda | ✅ `donde-video` (12/12) |
| El notebook: una parte principal y anexos organizados con lo probado y por qué | **Una historia por parte**: cómo funciona, cómo llegamos (lo probado y lo descartado, con capturas), ejemplos, medidas y límites. Lo de los anexos va dentro de cada parte, para no saltar de un sitio a otro | ✅ `cuaderno-final` (14/12) |
| Valora que probemos y decidamos con criterio | Cada decisión, con lo probado y lo descartado, en `docs/decisiones.md` y en «Cómo llegamos aquí» | |
| Defensa: primero la aplicación, después límites y lo probado. Los dos lo saben todo | Sección 7 | |

### El orden

| # | Qué | Estado |
|---|---|---|
| 1 | El cuaderno final programado | ✅ 14/12 (`cuaderno-final`, 470 tests) |
| 2 | Esta guía y el README al día | ✅ 14/12 |
| 3 | Unir `cuaderno-final` a `main` | ✅ 14/12 (PR #15) |
| 4 | `evidencias/`: los cuatro cuadernos por partes ejecutados en Colab desde `main`, enlazados desde cada parte | ✅ 14/12 |
| 4b | Rehacer el cuaderno con la forma del de la asignatura y las métricas de clase (`cuaderno-clase`) | ✅ 14/12 |
| 5 | **Ejecución definitiva** de `entrega/unlost.ipynb` entera en Colab con GPU, desde `main`: el tiempo, los enlaces y que las salidas se vean bien | 15/12 |
| 6 | Subir el seguimiento S3, que va atrasado | Pendiente |
| 7 | Repo público, comprobando antes que no hay otra app que se llame Unlost | Antes de entregar |
| 8 | **El comprimido** (el `.ipynb` ejecutado, los ejemplos de entrada y salida y el seguimiento final) y entregarlo en Moodle | **16/12 antes de las 23:59** |
| 9 | La defensa | 17/12, por confirmar |

### Cómo es el cuaderno de entrega

El profesor lo usará para ver qué hicimos y para corregir, y lo comparará con el cuaderno de la asignatura (`Practica_HCI.ipynb`). Por eso tiene su forma (`cuaderno-clase`, 14/12): cada parte empieza con `## N. Qué hace (Modelo)`, sin emojis (PR #23, 15/12), y una o dos frases, y debajo va el código plegado con su salida. Todo el texto suma entre 600 y 1.400 palabras (lo comprueba un test). Las imágenes van en base64 dentro del markdown, como en el del profesor, porque Colab pierde los adjuntos. Lo monta `scripts/exportar_notebook.py` con las piezas de `scripts/partes/`. Nada sin dato: lo que no se midió no sale.

| Parte | Qué lleva | Dónde se escribe |
|---|---|---|
| **Portada** | El título, qué es Unlost y la entrada y la salida. Después tres bloques: 1. Evolución del proyecto (lo que dijo el profesor en cada seguimiento y lo que cambió, 9 viñetas), 2. Arquitectura (un diagrama solo con el pipeline y 3 líneas) y 3. Metodología (los cuadernos de `evidencias/`, el repo y el flujo con OpenSpec, con su diagrama) | `general.py` |
| **4. Preparación del entorno** | Instalar, pedir los ejemplos que falten y las funciones de cada ejemplo y sus métricas | `comun.py` |
| **5. Código fuente** | Los 14 `.py`, uno por celda y plegados | `comun.py` |
| **6. Comprensión de la petición** | 5 tarjetas y los otros 10 audios en una tabla. Métricas: WER, matriz de confusión de los 15 y precision/recall por opción | `base.py` |
| **7. Lectura de la carta** | La preparada con Lucía y con Tom, cada una con su plato (SD 3.5), Da Enzo, Rione 13 con Tom y el cartel. Métricas: WER, matriz de colores de la preparada y precision/recall del verde | `carta.py` |
| **8. Localización** | El Panteón, Callao, Brașov y el castillo en foto y en las dos mitades del vídeo. Métricas: error en km y cuántas aciertan, dudan o fallan (sin matriz: no hay clases) | `donde.py` |
| **9. Control de seguridad** | Las dos parejas, lado a lado. Métricas: matriz por objeto y precision/recall del rojo | `control.py` |

Cada parte acaba con «Alternativas evaluadas» (una foto, dos viñetas y el enlace a su cuaderno de `evidencias/`) y sus métricas, con una línea que las lee. Lo que no entra (las demás cartas y fotos, la T4 y sus tiempos, los límites a fondo) está ejecutado en `evidencias/` y contado en esta guía y en `docs/decisiones.md`.

### Cómo trabajamos con git

1. **Una sola rama de trabajo a la vez** (13/12). Sale de `main` al día (`git switch main && git pull`), lleva su PR y se une antes de abrir otra. Las ramas unidas se borran, también en GitHub.
2. **Antes de unir**, trae `main`, pasa los tests y prueba en Colab. **Nada a `main` sin Colab.**
3. **Una tarea, un test, un commit**, con OpenSpec (`openspec/changes/<cambio>/`).
4. **Esta guía y el README se ponen al día con cada PR.**

### Cómo probar en Colab

**Se prueba el cuaderno de la parte que cambia, no el de entrega.** Se abre desde GitHub (Abrir cuaderno → GitHub → `ra-and5/unlost` → `main` → `cuadernos/1-base.ipynb`, `2-carta`, `3-donde` o `4-control`), se pone la GPU T4 (la base va también con CPU), **Ejecutar todo** y, cuando lo pida, se entra en la carpeta de `ejemplos/` que dice (la de su mismo nombre), Ctrl+A y Abrir. La carta pide antes el acceso al secreto `HF_TOKEN` (para SD 3.5), y hay que darlo al principio. El cuaderno de entrega se ejecuta entero una sola vez, en la ejecución definitiva. Si algo falla, se arregla en el `.py`, con su test, y se vuelve a generar el notebook. **Nunca** se arregla en Colab.

### Cada funcionalidad, el mismo ciclo

1. **La historia con criterios** (qué ve, qué oye, qué decide y qué contesta, con casos de «no lo sé»).
2. **La propuesta de OpenSpec**, revisando el design y sus supuestos.
3. **Una tarea cada vez**, con su test y su commit.
4. **Probar en Colab** con fotos, vídeos y audios de verdad.
5. **Archivar** el cambio y resumir las decisiones en `decisiones.md`.

### Reglas que no se saltan

- Cada tarea, su test y su commit. Nada se marca como hecho sin un test que pase o una salida que lo demuestre.
- El notebook no se edita a mano.
- Las cuentas y las reglas las hace el código. El LLM interpreta y explica, pero no decide solo.
- El código, lo más corto y simple posible, para poder defenderlo y encontrar cada cosa rápido. El profesor avisó el 03/12 de que el código largo generado por IA se nota.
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
