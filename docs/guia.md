# Guía de Unlost

Para Rares y Nikolas. Qué hay hecho, por qué está así, cómo estudiarlo y cómo seguir. Al día el 10/12/2026. En `main` están la base, la carta, ¿dónde estoy? y el control de seguridad, probados juntos en Colab. **Tras la S3 (10/12) la cinta sale**: Unlost se queda con tres funcionalidades, ¿dónde estoy? acepta vídeo y la carta dibuja el plato con un modelo generativo. El plan y el reparto están en la [sección 8](#8-cómo-seguir-hasta-la-entrega). El porqué de cada decisión y las pruebas que salieron mal están en [`decisiones.md`](decisiones.md).

## Índice

1. [Unlost en un minuto](#1-unlost-en-un-minuto)
2. [Lo que pide la práctica](#2-lo-que-pide-la-práctica)
3. [Cómo trabajamos y por qué](#3-cómo-trabajamos-y-por-qué)
4. [Qué hay en el repo](#4-qué-hay-en-el-repo)
5. [Cómo funciona, pieza a pieza](#5-cómo-funciona-pieza-a-pieza)
6. [Dónde estamos](#6-dónde-estamos-1012)
7. [Cómo estudiarlo (antes de la defensa)](#7-cómo-estudiarlo-antes-de-la-defensa)
8. [Cómo seguir hasta la entrega](#8-cómo-seguir-hasta-la-entrega)
9. [Glosario](#9-glosario)

---

## 1. Unlost en un minuto

Unlost es un asistente de viaje para gafas de realidad aumentada. Las gafas le pasan **una imagen** (lo que ves) y **un audio** (lo que pides), y Unlost contesta **por voz** y con **la imagen marcada**. Conoce tu **perfil** (idioma, moneda, alergias, dieta, presupuesto, viaje) y adapta cada respuesta a ti.

Tiene **tres funcionalidades**. Rares hizo la carta y ¿dónde estoy?, y Nikolas el control. La cuarta, la cinta, salió tras la S3 (10/12) porque el profesor prefiere tres muy distintas y bien hechas.

| Funcionalidad | Ejemplo | Modelo principal |
|---|---|---|
| **La carta sin sustos** | Miras una carta en otro idioma y te marca cada plato en verde, amarillo o rojo según tus alergias, tu dieta y tu presupuesto | Qwen3-VL lee la foto + reglas en código. **En marcha:** un modelo de difusión dibuja el plato recomendado |
| **El control de seguridad** | Miras la bandeja al dejarla en el escáner y al recogerla, y te dice si falta algo | OWLv2 (dónde hay objetos), CLIP (qué es cada uno) y DINOv2 (si es el mismo antes y después) |
| **¿Dónde estoy?** | Haces una foto de lo que tienes delante y te dice la ciudad y el barrio en un mapa, sin GPS. Sustituye al álbum del viaje desde el 08/12 | GeoCLIP. **En marcha:** también con un vídeo corto, fotograma a fotograma |

**Las tres están en `main`**, probadas en Colab. Lo que está en marcha va en sus ramas (sección 8). Debajo de todas está **la base**, que oye, decide qué pides, contesta y lo apunta todo.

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

El detalle de cada decisión (alternativas, riesgos y supuestos) está en el `design.md` de su cambio. Para la presentación y la defensa hay un archivo común, `docs/decisiones.md`, con una fila por decisión: fecha, qué se decidió, por qué, lo que aprendimos y el enlace a su `design.md`. Las pruebas que salieron mal también entran. **Al unir cada rama a `main`, quien la ha hecho resume ahí sus decisiones.** Cada uno, en la sección de su rama.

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
│   ├── imagen.py               pintar los recuadros de la foto de salida
│   ├── donde.py                ¿dónde estoy?: GeoCLIP, la duda por distancia, Nominatim y el mapa
│   ├── owl.py                  OWLv2, dónde hay objetos en la foto (lo usa el control)
│   ├── vectores.py             CLIP y DINOv2, una lista de números por imagen para compararlas
│   ├── control.py              el control: emparejar la bandeja de antes y la de después, colores y frases
│   └── asistente.py            junta todo en una sola función, atender()
├── tests/                      un archivo de tests por archivo de unlost/
├── scripts/exportar_notebook.py  genera el cuaderno de entrega y los cuadernos por partes
├── scripts/partes/             una pieza por parte (base, carta, donde, control), lo común y lo general (portada, resumen y anexos E y F)
├── ejemplos/                   una carpeta por cuaderno (1-base, 2-carta, 3-donde, 4-control) con sus audios, fotos y vídeo, y los JSON: ejemplos.json (con su frase), libres.json (prueba a ciegas), carta.json, donde.json y control.json
├── entrega/unlost.ipynb        el notebook que se entrega (generado, sin salidas todavía)
├── cuadernos/                  1-base, 2-carta, 3-donde y 4-control para probar cada parte (generados, no se entregan), y comparar_modelos.ipynb (histórico, ya no se genera)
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
| HoloYolo (U7): vídeo egocéntrico → objeto → visualización | Es el mismo pipeline: lo que ven las gafas → OWLv2, GeoCLIP o Qwen3-VL → recuadros y voz. ¿Dónde estoy? con vídeo lo hará fotograma a fotograma, como HoloYolo |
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

**Por qué solo el primer token.** Al principio sumábamos los de toda la palabra. Para Qwen, `album`, otra opción de entonces, es un token y `preparar` eran tres (`pre`, `par`, `ar`), y tras la primera prueba en Colab del 06/12 pensamos que la suma castigaba a las palabras largas. La segunda vuelta lo desmintió. Sumando y con el primer token salieron las mismas seguridades, así que la suma no castigaba a las largas y el fallo venía de otro sitio. Nos quedamos con el primer token porque es más simple. Basta con una sola pasada del modelo en vez de una por opción. Las cinco opciones empiezan por tokens distintos (`cart`, `c`, `control`, `don`, `ning`), así que el primero basta para distinguirlas, y el código avisa si un día dos empiezan igual.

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

Cada parte de Unlost tiene su pieza en `scripts/partes/` (`base.py`, `carta.py`, `donde.py` y `control.py`), con la misma forma. Dice qué instala además de lo común (`PAQUETES`), en qué carpeta de `ejemplos/` están sus archivos (`CARPETA`, con el nombre de su cuaderno) y cuáles necesita (`archivos`), su **parte principal** (pocos ejemplos, «Problemas y cómo los resolvimos» y un enlace a su anexo) y su **parte a fondo** (el anexo, con el resto de ejemplos, los modelos probados y los límites con sus números). `comun.py` tiene lo que comparten todos y `general.py`, la portada, el resumen y los anexos E (la T4) y F (cómo trabajamos).

Con esas piezas, el exportador genera dos cosas.

- **`entrega/unlost.ipynb`, el que se entrega.** Portada con índice, preparación, el código, la parte principal de cada pieza, el resumen y los anexos A a F. Cada parte enlaza con su anexo y cada anexo vuelve a su parte.
- **`cuadernos/1-base.ipynb` a `4-control.ipynb`, para trabajar.** Cada uno lleva todo el código (definirlo tarda segundos, porque los modelos se cargan al usarlos), pero instala y pide solo lo suyo, con su parte principal y su anexo. El de la base no pide GPU.

Cada ejemplo es una celda que reproduce tu pregunta, enseña qué oyó y qué eligió («se esperaba carta»), reproduce la respuesta y debajo su línea de registro. La celda de los ejemplos comprueba los archivos que necesita ese cuaderno y pide, carpeta por carpeta, las que tienen alguno que falte. Cada carpeta se sube entera, con Ctrl+A. Los 5 audios que usan dos cuadernos (`c10` y `c14` en la base y en ¿dónde estoy?, `c3` y `c7` en la base y en el control) están en las dos carpetas, y un test comprueba que son copias idénticas.

La **prueba a ciegas** (anexo A) son cinco audios de `ejemplos/libres.json` que no tienen la frase escrita en ningún sitio. Solo se sabe qué perfil habla y qué debería elegir Unlost, así que se comprueba si acierta con frases que no se usaron al programarlo.

### Los tests

Hay 316 (10/12), uno o varios por cada escenario de las specs. En `tests/test_asistente.py` hay un test por cada criterio de la historia (del 1 al 10), con Lucía y Tom, más uno de que dos peticiones no se pisan en `salidas/` y otro de que la imagen llega al registro. Los de la carta están en `test_cambio.py`, `test_carta.py`, `test_lectura_carta.py`, `test_imagen.py` y al final de `test_asistente.py`, con Qwen3-VL, LLM y cambio de mentira. `tests/carta_preparada_qwen.json` es lo que tiene que devolver Qwen3-VL con la carta preparada. Los de ¿dónde estoy? están en `test_donde.py` y los del control en `test_owl.py`, `test_vectores.py` y `test_control.py`.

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

**7. La recomendación por voz** (`carta.py`). La voz dice **todos los verdes**. Qwen solo responde cuáles son típicos de la cocina del país del idioma de la carta (it → italiana), y esos van primero, con «típico de Italia» o «a typical Italian dish». No se pregunta por el destino del perfil, porque a Tom, que va a Lisboa, le salió la amatriciana «typical of Lisboa» con una carta romana. Los demás van del más barato al más caro. Los tres primeros llevan su porqué (vegetariano, sin gluten según la carta, el precio) y los demás se nombran («También puedes pedir…»). Todo lo que se dice lo escribe el código, así que la voz nunca nombra un ingrediente (criterio 8). **Por qué así.** Al principio Qwen escribía una línea por plato y el código la filtraba (ingredientes, alérgenos, idioma, nombre repetido). Salieron «tonnarellis italianos con queso y pimienta» y «un plato típico de tonnarella», y en Colab casi todas acababan descartadas y la voz se callaba verdes. Con el recorte del código del 07/12, la frase pasó a escribirla el código.

> «Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €. Confírmalo con el camarero antes de pedir.»

**8. La foto marcada** (`imagen.py`). Un recuadro del color de cada plato, en la caja que da Qwen3-VL, con su precio, o con el «?» y la pregunta, en `salidas/<nombre del audio>_<nombre de la foto>.jpg`, para que la misma pregunta con varias cartas no se pise. Un plato sin caja válida sale en la voz y en el registro, pero no se pinta. `imagen.py` no sabe nada de cartas, así que lo pueden usar las demás funcionalidades.

**En el notebook, en dos partes** (`ejemplos/carta.json`). En «Cómo funciona», `carta_preparada.png`, una carta de prueba que hicimos nosotros para que salgan los cuatro colores, con Lucía y con Tom. Lleva la lista de números de cada plato y la leyenda al pie, y se dibuja con `scripts/hacer_carta_preparada.py`. Debajo de cada ejemplo, `ver_ejemplo` compara plato a plato el color que sale con el esperado (✓ o ✗), en orden, porque el modelo puede escribir el nombre un poco distinto. Antes de los ejemplos se cuenta lo que probamos antes, Qwen 1.5B y la tabla de frases. En «Pruebas con cartas reales de Roma», cuatro cartas de verdad (Rione 13, Da Enzo, Voglia di Pizza y Mama Eat) sin colores esperados, para ver qué hace con cartas que no hemos preparado. Al final, el cartel del metro del criterio 9.

**Lo que no hace.** No sabe si un plato lleva un alérgeno cuando la carta no lo dice. No ve que a un plato le falta un número (en Rione 13 a La gialla le faltó el 8, y a Tom le saldría verde). No lee los alérgenos escritos con palabras («contiene glutine»), solo los números, ni una carta que cambie el orden del reglamento. No comprueba el «sí» vegetariano del modelo. No lee la carta en voz alta sin foto y no elige restaurante.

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

**5. El registro** gana un bloque `donde` con los 3 puntos y su probabilidad, la distancia mayor, si dudó y por qué, la ciudad y la zona o por qué no hay nombre, y el mapa o por qué no lo hay (criterio 7).

**En el notebook** (`ejemplos/donde.json`). Seis fotos, cada una con su autor y su licencia. El Panteón, Trevi y el Vicolo del Cedro (un callejón de Trastevere, el criterio 4) con Lucía, el tranvía 28 en Alfama con Tom, y dos fotos nuestras que no están en internet, una azotea de Callao en Madrid y la ladera de Tâmpa en Brașov. Desde el 12/12, también el castillo de San Fernando (Alicante) con una foto y con un giro en vídeo desde el mismo sitio, cortado en dos mitades (pinos y cielo, y la ciudad y el mar), para comparar. `ver_ejemplo` enseña la foto, el mapa y a cuántos km del sitio real cae el punto. Las coordenadas reales solo las usa el cuaderno, Unlost no las conoce.

**Lo que no hace** (los límites del cuaderno, criterio 5). Acierta la zona y no la calle. Con un sitio genérico se pierde, y si los 3 puntos caen juntos en otro sitio lo dice sin dudar, porque la regla de los 25 km no puede cazar un error seguro. Las fotos famosas pueden estar en el entrenamiento de GeoCLIP, y acertarlas puede ser memoria, por eso están las dos nuestras.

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

**En el notebook** (`ejemplos/control.json`). Tres fotos de una bandeja nuestra. Antes nombra los 7 objetos, sin las llaves dice «Te faltan las llaves y el mando del coche» y con todo, «Lo tienes todo».

**Lo que no hace.** Los umbrales salen de una sola bandeja. No sabe cuál de dos objetos iguales ha vuelto. Solo reconoce los objetos de su lista.

---

## 6. Dónde estamos (10/12)

| | Estado |
|---|---|
| Base (perfil, decisión, mensajes, registro, notebook) | ✅ Hecha, con tests y probada en Colab |
| El clasificador | ✅ Sin la cinta desde `quitar-cinta`, probado en Colab el 12/12 con `cuadernos/1-base.ipynb`. 7 de 10 criterios y 1 de 5 a ciegas. Con la cinta (08/12) había dado 8 de 9 y 1 de 5 |
| **La carta sin sustos** | ✅ Con Qwen3-VL, probada en Colab el 09/12. 6 de 7 en la carta preparada, con los Carciofi alla giudia en gris como límite |
| **¿Dónde estoy?** | ✅ Probada en Colab el 08/12. Acierta la zona en cinco de seis fotos. Brașov cae en Italia sin dudar, como límite |
| **El control de seguridad** | ✅ Probado en Colab el 09/12. Los cuatro casos (tres fotos) dieron lo esperado. Los umbrales salen de una sola bandeja, como límite |
| ~~La cinta~~ | ❌ Fuera desde la S3 (10/12). Su rama solo tenía la propuesta de OpenSpec |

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

Nikolas, primero acepta la invitación al repo en GitHub. Después, los dos igual.

```bash
git clone https://github.com/ra-and5/unlost.git   # Rares ya lo tiene en ~/Proyectos/unlost
cd unlost
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -v        # tienen que salir 316 passed (10/12)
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
6. La carta: `unlost/lectura_carta.py`, `unlost/carta.py`, `unlost/cambio.py` e `unlost/imagen.py`
7. ¿Dónde estoy?: `unlost/donde.py` y `ver_donde` en `asistente.py`
8. El control: `unlost/owl.py`, `unlost/vectores.py`, `unlost/control.py` y `ver_bandeja` en `asistente.py`

De las funcionalidades, lo que más preguntan es **qué decide el modelo y qué decide el código**. En las tres, el modelo mira (lee la carta, da 3 puntos en el mapa o dice dónde hay objetos) y el código decide (el color, la duda y el estado) con reglas y umbrales. Lo que Unlost dice son frases fijas (`MENSAJES`, `FRASES`, `PREGUNTAS_CAMARERO`, `FRASES_DONDE`, `FRASES_CONTROL`). La única línea que viene del modelo es «típico de…» en la carta.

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

1. ~~¿**Cuántos ejemplos** de entrada y salida quiere por funcionalidad, y cuánto código en el notebook final?~~ Una parte principal con unos cuantos ejemplos y, al final, anexos con todo lo probado (S3, 10/12).
2. ~~¿La «**memoria**» del enunciado es el notebook o un documento aparte?~~ El notebook, con sus anexos (S3, 10/12).
3. ¿Qué espera del **vídeo** para el extra, fotograma a fotograma o seguimiento de objetos? Sin contestar. El vídeo va en ¿dónde estoy?, fotograma a fotograma.
4. ¿La defensa es el **jueves 17/12**? Moodle fija la entrega el 16/12 a las 23:59. Sin contestar.
5. ~~¿Le parece mejor usar **Qwen3-VL-4B también para elegir la funcionalidad**?~~ No será exigente con la memoria: que lo probemos si queremos (S3, 10/12). Sin contestar: ¿cómo ve que la seguridad de los alérgenos sea «el código traduce los números con la tabla europea y Unlost pide confirmarlo con el camarero»?
6. ~~¿Hay **nota mínima por bloque** para que cuente la media?~~ Cree que un 50 % (S3, 10/12).
7. ¿Cuánto pesa el bloque 3 en el **2.º parcial** (¿el 20/01/2027, tipo test?) y qué tipo de preguntas habrá? Sin contestar.

Lo que diga se apunta en el diario el mismo día.

---

## 8. Cómo seguir hasta la entrega

### Lo que dijo el profesor y cómo lo aplicamos

| Lo que dijo (S3, 10/12) | Qué hacemos | Quién | Dónde |
|---|---|---|---|
| Tres funcionalidades muy distintas y bien hechas, mejor que cuatro regulares | **Fuera la cinta.** El clasificador elige entre carta, control, donde o ninguna | Rares | Rama `quitar-cinta` |
| Casi todo es visión. La carta es un LLM con *prompting*: un modelo pequeño extra, por ejemplo generar la imagen del plato | **La carta dibuja el plato recomendado** con un modelo de difusión pequeño, marcado como «imagen orientativa». Nunca decide nada de alérgenos | Nikolas | Rama `carta-plato` |
| (Javier, S2) Las notas más altas, para quien tenga vídeo | **¿Dónde estoy? con vídeo:** GeoCLIP a 1 fotograma por segundo y se juntan los puntos. Si los fotogramas no coinciden, duda | Rares | Rama `donde-video` |
| El notebook: una parte principal y anexos organizados con lo probado y por qué | **Notebook en dos partes.** Arriba, cada funcionalidad (qué hace → ejemplos → límites). Abajo, los anexos (modelos probados, comparaciones y pruebas que salieron mal), con un enlace de ida y vuelta a la celda de cada funcionalidad | Rares | Rama `cuadernos` (hecha el 12/12) |
| Valora que probemos y decidamos con criterio | Cada rama apunta en `docs/decisiones.md` lo que probó, lo que descartó y por qué. Eso alimenta los anexos | Los dos | Su sección de `decisiones.md` |
| Defensa: primero la aplicación, después límites y lo probado. Los dos lo saben todo | Cada uno revisa el PR del otro hasta poder explicarlo | Los dos | Sección 7 |

### El reparto y el orden

| # | Qué | Quién | Rama | Archivos que toca | Hecho cuando |
|---|---|---|---|---|---|
| 0 | Cerrar el PR #4 y borrar la rama `f3-cinta` | Nikolas | — | — | Hoy |
| 1 | Quitar la cinta del clasificador, de sus ejemplos y de sus mensajes | Rares | `quitar-cinta` | `clasificador.py`, `tests/test_clasificador.py`, `tests/test_asistente.py`, `ejemplos/ejemplos.json`, los textos del clasificador en `exportar_notebook.py`, y lo que cuenta el clasificador en esta guía (§5, §6 y §7) y en el README | c2 y c6 pasan a esperar `ninguna` y salen los dos ejemplos de la cinta de la pregunta. Tests en verde, Colab del clasificador y unida a `main` **antes que las otras dos** |
| 2a | ¿Dónde estoy? con vídeo | Rares | `donde-video` | `donde.py`, `ver_donde` en `asistente.py`, `scripts/partes/donde.py`, `tests/test_donde.py`, un vídeo en `ejemplos/` | Colab con el vídeo y unida |
| 2b | La imagen del plato | Nikolas | `carta-plato` | **`plato.py` nuevo**, `tests/test_plato.py`, `ver_carta` en `asistente.py`, `scripts/partes/carta.py` (con lo que instala en `PAQUETES`) | Colab con la carta preparada y unida |
| 1b | Cuadernos por partes y cuaderno de entrega con anexos | Rares | `cuadernos` (sale de `quitar-cinta`) | `scripts/partes/`, `exportar_notebook.py` y sus tests | Hecha el 12/12. Falta Colab de `1-base`, que sirve también para `quitar-cinta`, y unir las dos **antes que 2a y 2b** |
| 3 | Repasar el cuaderno de entrega con lo de 2a y 2b, y arreglar los enlaces, que en Colab no saltan dentro del cuaderno | Rares | `cuaderno-final` | Los textos de `scripts/partes/` | Después de unir 2a y 2b |
| 4 | Ejecución definitiva en Colab, seguimiento final y comprimido | Los dos | — | — | 15/12 |
| 5 | Entregar en Moodle | Rares | — | — | **16/12 antes de las 23:59** |

2a y 2b van **a la vez**, cada una en su pieza de `scripts/partes/`. Hasta que se una `cuadernos`, Nikolas puede elegir el modelo y escribir `plato.py` con sus tests, sin tocar el exportador. Antes de programar 2b, el primer paso es elegir el modelo de difusión: dos o tres candidatos, comprobando que existen, su licencia, cuánto ocupan y cuánto tardan en la T4. El elegido y los descartados van a `decisiones.md`.

### Cómo es el cuaderno de entrega

El profesor lo usará para ver qué hicimos y para corregir. La parte principal enseña que funciona y cómo resolvimos los problemas, sin todo el detalle. Los anexos son para profundizar en lo que quiera. Como en Colab el código tiene que ir arriba para que lo de abajo funcione, empieza con un índice con enlaces. Lo monta `scripts/exportar_notebook.py` con las piezas de `scripts/partes/` (decidido el 12/12: los anexos van dentro, y se entrega un solo cuaderno).

| Parte | Qué lleva | Dónde se escribe |
|---|---|---|
| **Portada** | Qué es Unlost, Lucía y Tom, cómo leerlo y un **índice con enlaces** a cada parte y a cada anexo | `general.py` |
| **Preparación** | Instalar, pedir los archivos que falten y la función que enseña cada ejemplo | `comun.py` |
| **El código** | Los `.py`, uno por celda, con su docstring | `comun.py` |
| **La base** | 5 audios: carta (Lucía y Tom), control, dónde y el tiempo de mañana, que es «ninguna». La maleta (c2 y c6), como límite en el anexo A | `base.py` |
| **La carta** | La preparada con Lucía y con Tom y Rione 13 con Lucía. Falta la imagen del plato (2b) | `carta.py` |
| **¿Dónde estoy?** | Callao y Brașov como límite, las dos fotos nuestras. Falta el vídeo (2a) | `donde.py` |
| **El control** | Antes del escáner y sin las llaves | `control.py` |
| **En resumen** | Qué hace el modelo y qué decide el código en cada parte, y que lo que dice Unlost son frases nuestras | `general.py` |
| **Anexos** | A. La base a fondo (los demás criterios y la prueba a ciegas) · B. La carta a fondo (Qwen 1.5B, la comparación con 3B y 7B, el paso a Qwen3-VL, las demás cartas reales y el cartel) · C. ¿Dónde estoy? a fondo (las demás fotos y los límites) · D. El control a fondo (la bandeja con todo y los límites) · E. La T4, memoria y tiempos · F. Cómo trabajamos. Cada anexo lleva **↩ volver** | La pieza de cada parte, y E y F en `general.py` |

Cada parte principal acaba con «Problemas y cómo los resolvimos» (tres puntos), sus límites en una línea y **→ Anexo**. No se escribe nada sin dato: lo que no se midió (por ejemplo, Whisper base frente a small) no sale.

### Cómo trabajar a la vez sin pisarnos

1. **Cada cosa en su rama, nacida de `main` al día.** Antes de crearla, `git switch main && git pull`.
2. **Solo tocas los archivos de tu fila** del reparto. Si necesitas cambiar otro, avisa antes en el chat.
3. **`asistente.py` se toca solo en tu función** (`ver_donde` o `ver_carta`), sin reordenar ni reformatear nada más. **Lo del cuaderno, solo en tu pieza** (`scripts/partes/donde.py` o `scripts/partes/carta.py`). `exportar_notebook.py`, `comun.py` y `general.py` no se tocan en 2a ni en 2b. Así git une los dos cambios solo.
4. **Lo nuevo va en un archivo nuevo** siempre que se pueda (`plato.py`), y `asistente.py` solo lo llama.
5. **`decisiones.md`: cada uno escribe solo en la sección de su rama**, que ya está creada al final. Nadie añade filas al final del archivo.
6. **Esta guía y el README los actualiza Rares.** Nikolas pone lo suyo en la descripción de su PR y Rares lo pasa aquí.
7. **Antes de abrir el PR**, trae `main` (`git fetch && git merge origin/main`), pasa los tests y prueba en Colab. **Nada a `main` sin Colab**, y el PR lo revisa el otro.
8. **Una tarea, un test, un commit**, con OpenSpec como hasta ahora (`openspec/changes/<rama>/`).

### Cómo probar en Colab

**Se prueba el cuaderno de tu parte, no el de entrega.** Se abre desde GitHub (Abrir cuaderno → GitHub → `ra-and5/unlost` → la rama que toque → `cuadernos/1-base.ipynb`, `2-carta`, `3-donde` o `4-control`), se pone la GPU T4 (la base va también con CPU), **Ejecutar todo** y, cuando lo pida, se entra en la carpeta de `ejemplos/` que dice (la de su mismo nombre), Ctrl+A y Abrir. Así solo se cargan los modelos de esa parte y se gasta poco cupo. El cuaderno de entrega se ejecuta entero solo el 15/12. Si algo falla, se arregla en el `.py`, con su test, y se vuelve a generar el notebook. **Nunca** se arregla en Colab. Ojo al cupo de GPU: una vuelta por rama, no más.

### Cada funcionalidad, el mismo ciclo

1. **La historia con criterios** (qué ve, qué oye, qué decide y qué contesta, con casos de «no lo sé»).
2. **La propuesta de OpenSpec**, revisando el design y sus supuestos.
3. **Una tarea cada vez**, con su test y su commit.
4. **Probar en Colab** con fotos, vídeos y audios de verdad.
5. **Archivar** el cambio y resumir las decisiones en `decisiones.md`.

### Lo que queda hasta la entrega

| Días | Qué |
|---|---|
| 10/12 | Cerrar el PR #4 (Nikolas), `quitar-cinta` (Rares), elegir el modelo de difusión y subir el **seguimiento S3** |
| 11/12 a 13/12 | `donde-video` (Rares) y `carta-plato` (Nikolas) a la vez, cada una unida tras su Colab |
| 13/12 a 14/12 | `cuaderno-final`: repasar los textos del cuaderno de entrega con el vídeo y la imagen del plato |
| 15/12 | Ejecución definitiva en Colab, **montar el comprimido** (notebook, ejemplos de entrada y salida y seguimiento final) y ensayar la defensa |
| 16/12 | **Entregar** en Moodle antes de las 23:59 |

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
