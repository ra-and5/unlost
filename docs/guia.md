# Guía de Unlost

Para los dos. Qué hace Unlost, por qué está así, cómo defenderlo y cómo estudiarlo. Al día el 16/12/2026. Unlost tiene tres funcionalidades (la carta, ¿dónde estoy? y el control), cada una probada en Colab con su cuaderno. La carta dibuja el plato que elijas y ¿dónde estoy? acepta vídeo. El guion de la defensa, celda a celda, está en la [sección 5](#5-guion-de-la-defensa). El porqué de cada decisión y las pruebas que salieron mal están en [`decisiones.md`](decisiones.md).

## Índice

1. [Unlost en un minuto](#1-unlost-en-un-minuto)
2. [Lo que pide la práctica](#2-lo-que-pide-la-práctica)
3. [Cómo trabajamos y por qué](#3-cómo-trabajamos-y-por-qué)
4. [Cómo funciona, pieza a pieza](#4-cómo-funciona-pieza-a-pieza)
5. [Guion de la defensa](#5-guion-de-la-defensa)
6. [Cómo estudiarlo (antes de la defensa)](#6-cómo-estudiarlo-antes-de-la-defensa)
7. [Cómo seguir](#7-cómo-seguir)
8. [Glosario](#8-glosario)

---

## 1. Unlost en un minuto

Unlost es un asistente de viaje para gafas de realidad aumentada. Las gafas le pasan **una imagen** (lo que ves) y **un audio** (lo que pides), y Unlost contesta **por voz** y con **la imagen marcada**. Conoce tu **perfil** (idioma, moneda, alergias, dieta, presupuesto, viaje) y adapta cada respuesta a ti.

Tiene **tres funcionalidades**. La cuarta, la cinta, salió tras la S3 (10/12) porque el profesor prefiere tres muy distintas y bien hechas.

| Funcionalidad | Ejemplo | Modelo principal |
|---|---|---|
| **La carta sin sustos** | Miras una carta en otro idioma y te marca cada plato en verde, amarillo o rojo según tus alergias, tu dieta y tu presupuesto, y en gris lo que la carta no aclara | Qwen3-VL lee la foto + reglas en código. SD 3.5 Medium dibuja el plato verde que elijas por su número |
| **El control de seguridad** | Miras la bandeja al dejarla en el escáner y al recogerla, y te dice si falta algo | OWLv2 (dónde hay objetos), CLIP (qué es cada uno) y DINOv2 (si es el mismo antes y después) |
| **¿Dónde estoy?** | Haces una foto de lo que tienes delante y te dice la ciudad y el barrio en un mapa, sin GPS. Sustituye al álbum del viaje desde el 08/12 | GeoCLIP, con una foto o con un vídeo corto, fotograma a fotograma |

**Las tres están en `main`**, probadas en Colab. Debajo de todas está **la base**, que oye, decide qué pides, contesta y lo apunta todo.

---

## 2. Lo que pide la práctica

| Qué | Detalle |
|---|---|
| Entrega | Un **comprimido** con el notebook `.ipynb` (con las salidas ya generadas), los **ejemplos de entrada y salida** con los que se ha validado y el **seguimiento final**, el **16/12 a las 23:59** en Moodle |
| Defensa | Oral e individual, el 17/12. Cada uno tiene que poder explicar **todo** |
| Nota | 60 % implementación y seguimiento, 40 % defensa, con mínimo un 50 % en cada parte |
| Lo que puntúa | **La lógica del medio**, es decir, qué decide el sistema con lo que oye y ve. Oír (Whisper) y hablar (gTTS) son lo básico |
| Lo que no cuenta | Traducir sin más o guardar un historial no es una funcionalidad |
| Generalizar | Otros idiomas, otras cartas, otros países. Nada atado a una foto concreta |
| Todo en local | Los modelos corren en Colab con GPU. gTTS vale aunque use internet, lo validó el profesor |
| Demo | No es en directo. Ejemplos grabados y salidas ya generadas en el notebook |

---

## 3. Cómo trabajamos y por qué

### El código va en archivos `.py` y el notebook se genera

El profesor quiere un notebook, pero escribir directamente en un notebook tiene dos problemas. No se pueden hacer tests y los cambios en git son ilegibles (un notebook es un JSON enorme). Por eso el código vive en archivos `.py` dentro de `unlost/`, cada uno con sus tests, y un script (`scripts/exportar_notebook.py`) los junta en `entrega/unlost.ipynb`. **El notebook no se edita a mano**. Si hay que cambiar algo, se cambia el `.py` y se vuelve a generar.

### OpenSpec, una tarea cada vez

[OpenSpec](https://github.com/Fission-AI/OpenSpec) es una forma de planificar antes de programar. El recorrido de cada trozo de trabajo es este.

```
Historia con criterios de aceptación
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

## 4. Cómo funciona, pieza a pieza

### Dónde está cada cosa

```
unlost/
├── unlost/                     el código de Unlost, un archivo por pieza (cada uno, más abajo)
│   ├── la base                 perfil.py, registro.py, voz.py, clasificador.py y asistente.py
│   ├── la carta                cambio.py, carta.py, lectura_carta.py, plato.py e imagen.py
│   ├── ¿dónde estoy?           donde.py
│   └── el control              owl.py, vectores.py y control.py
├── tests/                      los tests de cada pieza de unlost/, de los cuadernos y de las comparaciones
├── scripts/exportar_notebook.py  genera el cuaderno de entrega y los cuadernos por partes
├── scripts/partes/             una pieza por parte (base, carta, donde, control), lo común y la portada
├── scripts/hacer_carta_preparada.py  dibuja ejemplos/2-carta/carta_preparada.png, y la comparación de lectores saca de él los precios reales
├── scripts/hacer_comparar_*.py   generan los cuadernos de las dos comparaciones de modelos de la carta
├── ejemplos/                   una carpeta por cuaderno (1-base, 2-carta, 3-donde, 4-control) con sus audios, fotos y vídeo, y los JSON: ejemplos.json (con su frase), libres.json (prueba a ciegas), carta.json, donde.json y control.json
├── entrega/unlost.ipynb        el notebook que se entrega, generado y ejecutado en Colab el 15/12, con sus salidas
├── evidencias/                 los cuadernos por partes y las dos comparaciones de modelos, ya ejecutados en Colab
├── cuadernos/                  1-base, 2-carta, 3-donde y 4-control para probar cada parte, y comparar_plato.ipynb y comparar_lectura.ipynb para las comparaciones de modelos (generados y sin ejecutar, los ejecutados están en evidencias/)
├── salidas/                    la respuesta hablada de cada petición, con el nombre de su audio (se genera, no se sube)
├── openspec/
│   ├── config.yaml             contexto y reglas del proyecto
│   ├── specs/                  lo que Unlost ya hace, una carpeta por capacidad
│   └── changes/                lo que se está construyendo, y en archive/ lo ya terminado
├── docs/guia.md                esta guía
├── docs/decisiones.md          una fila por decisión, para la defensa
├── docs/entrega/               las imágenes del cuaderno de entrega y del README
├── docs/entrega/arquitectura.html y openspec.html  el origen de arquitectura.jpg y openspec.jpg, con el comando de Chrome para rehacerlas en su primera línea
├── docs/entrega/plato_modelos.jpg  los 7 platos dibujados por los tres modelos de difusión (resultados.json, sus tiempos)
├── requirements-dev.txt        lo que hace falta en el portátil (solo pytest)
└── pytest.ini                  configuración de los tests
```

### Qué decide el modelo y qué decide el código

Es lo que más preguntan. En las tres funcionalidades, el modelo mira (lee la carta, da 3 puntos en el mapa o dice dónde hay objetos) y el código decide (el color, la duda y el estado) con reglas y umbrales. Lo que Unlost dice son frases fijas (`MENSAJES`, `FRASES`, `PREGUNTAS_CAMARERO`, `FRASES_DONDE`, `FRASES_CONTROL`, `FRASES_PLATO`). La única línea que viene del modelo es «típico de…» en la carta.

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

**Por qué solo el primer token.** Al principio sumábamos los de toda la palabra. Para Qwen, `album`, otra opción de entonces, es un token y `preparar` eran tres (`pre`, `par`, `ar`), y tras la primera prueba en Colab del 06/12 pensamos que la suma castigaba a las palabras largas. La segunda vuelta lo desmintió. Sumando y con el primer token salieron seguridades casi iguales (0,604 frente a 0,608), así que la suma no castigaba a las largas y el fallo venía de otro sitio. Nos quedamos con el primer token porque es más simple. Basta con una sola pasada del modelo en vez de una por opción. Las cuatro opciones empiezan por tokens distintos (`cart`, `control`, `don`, `ning`), así que el primero basta para distinguirlas, y el código avisa si un día dos empiezan igual.

**Ejemplos resueltos (few-shot).** La pregunta lleva ocho frases ya resueltas, dos por opción (una en español y otra en inglés), que están en `EJEMPLOS_PREGUNTA`. Enseñan al modelo la frontera que más fallaba. «¿Dónde puedo cenar cerca del hotel?» es ninguna y «¿Cuál de estos platos no lleva lactosa?» es carta, aunque las dos hablen de comer. Ninguna es una frase de la demo ni de la prueba a ciegas, y un test lo comprueba, porque si no le estaríamos dando al modelo la respuesta de lo que evaluamos.

```
"¿qué puedo comer aquí?"  →  carta 99 %   control 1 %   donde 0 %   ninguna 0 %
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
| La primera no llega a **0,7** (umbral) | **Duda**. No se fía y pregunta | «Where am I?»: donde 63 %, ninguna 34 % |
| Si no | Elige la primera, que puede ser **carta, control, donde o ninguna** | «¿Qué puedo comer aquí?»: carta 99 % |

**Por qué el umbral es 0,7.** Se ajustó con datos en Colab. Empezó en 0,5, y en la prueba a ciegas «¿Eres del Barça o del Madrid?» salió carta con 0,504, cuando el acierto más flojo dio 0,81. Con 0,7 pasaban todos los aciertos de entonces y se frenaba ese caso (03/12). En el cuaderno de entrega, «Where am I?» se queda en 0,63 y Unlost pregunta, que es el fallo seguro. Antes había también un margen, lo mínimo que la primera tenía que sacarle a la segunda, pero con un umbral de 0,7 no decidía nada (los porcentajes suman 1) y se quitó.

**Lo que dice Unlost** son frases escritas a mano en español y en inglés, no las redacta el LLM.

| Caso | Lo que dice (Lucía) |
|---|---|
| Ninguna | «Eso no lo sé hacer. Puedo decirte qué puedes comer de una carta, mirar que no te dejes nada en la bandeja del control y decirte dónde estás.» |
| Duda entre dos funcionalidades | «No estoy seguro de lo que me pides. ¿Quieres que mire si está todo en tu bandeja o que mire qué puedes comer?» |
| Duda entre una funcionalidad y «ninguna» | «No estoy seguro de lo que me pides. ¿Quieres que te diga dónde estás?» Solo ofrece la que tiene sentido, no una tercera que casi no puntúa |

### `registro.py`, dejar rastro de todo

Cada petición añade una línea a `registro.jsonl`.

```json
{"fecha": "2026-12-15T18:20:05", "audio": "ejemplos/1-base/c5_que_tiempo_hace.wav", "imagen": null,
 "oido": "¿Qué tiempo hace mañana?", "idioma": "es", "eleccion": "ninguna",
 "seguridades": {"carta": 0.0, "control": 0.0, "donde": 0.0, "ninguna": 1.0},
 "modelos": {"transcripcion": "whisper-small", "clasificacion": "Qwen/Qwen2.5-1.5B-Instruct", "voz": "gTTS"},
 "motivo": "ninguna con 1.00, por encima del umbral 0.7",
 "respuesta": "Eso no lo sé hacer. ...", "audio_respuesta": "salidas/c5_que_tiempo_hace.mp3", "imagen_respuesta": null,
 "error_voz": null, "tiempos": {"oir": 0.6, "entender": 0.4, "hacer": 0.0, "hablar": 0.5},
 "carta": null, "donde": null, "control": null, "plato": null}
```

**Por qué.** En la defensa se puede enseñar **por qué** Unlost eligió lo que eligió, con números. Y los tests pueden leerlo para comprobar que todo pasó como debía.

Si gTTS falla (por ejemplo, sin internet), Unlost devuelve igualmente la respuesta escrita, deja `audio_respuesta` vacío y apunta el error en `error_voz`.

### `asistente.py`, juntarlo todo

`atender(audio, perfil, imagen=None)` encadena las piezas y devuelve lo que oyó, lo que eligió, el texto y la ruta del audio de la respuesta en `salidas/`. Recibe los modelos como argumentos (por defecto, los de verdad) para que los tests puedan pasarle los de mentira.

### `scripts/exportar_notebook.py` y `scripts/partes/`, los cuadernos

Cada parte de Unlost tiene su pieza en `scripts/partes/` (`base.py`, `carta.py`, `donde.py` y `control.py`), con la misma forma. Dice qué instala además de lo común (`PAQUETES`), en qué carpeta de `ejemplos/` están sus archivos (`CARPETA`, con el nombre de su cuaderno) y cuáles necesita (`archivos`), y su parte del cuaderno (`entrega(raiz)`), con la forma del cuaderno de la asignatura: `## N. Qué hace (Modelo)` → los ejemplos plegados → «Alternativas evaluadas», con sus tablas y el enlace a su cuaderno de `evidencias/` → las métricas y lo que dicen → «Límites». `comun.py` tiene lo que comparten todos y `general.py`, la portada (el pipeline, la entrada y la salida y la historia del proyecto).

Con esas piezas, el exportador genera dos cosas.

- **`entrega/unlost.ipynb`, el que se entrega.** Con la forma del cuaderno de la asignatura: portada con el pipeline, preparación, el código (plegado) y las cuatro partes, cada una con sus métricas. Sin anexos. Lo que no entra está ejecutado en `evidencias/`, y cada parte lo enlaza.
- **`cuadernos/1-base.ipynb` a `4-control.ipynb`, para trabajar.** Cada uno lleva todo el código (definirlo tarda segundos, porque los modelos se cargan al usarlos), pero instala y pide solo lo suyo, con su parte. El de la base no pide GPU.

Cada ejemplo es una celda que reproduce tu pregunta, enseña qué oyó y qué eligió («se esperaba carta»), reproduce la respuesta y debajo su línea de registro. La celda de los ejemplos comprueba los archivos que necesita ese cuaderno y pide, carpeta por carpeta, las que tienen alguno que falte. Cada carpeta se sube entera, con Ctrl+A. Los 5 audios que usan dos cuadernos (`c10` y `c14` en la base y en ¿dónde estoy?, `c3` y `c7` en la base y en el control) están en las dos carpetas, y un test comprueba que son copias idénticas.

La **prueba a ciegas** (en la parte de la base) son cinco audios de `ejemplos/libres.json` que no tienen la frase escrita en ningún sitio. Solo se sabe qué perfil habla y qué debería elegir Unlost, así que se comprueba si acierta con frases que no se usaron al programarlo.

### Los tests

Hay 464 (16/12): 462 pasan y 2 se saltan si no está OpenCV. Uno o varios por cada escenario de las specs. En `tests/test_asistente.py` hay un test por cada criterio de la historia (del 1 al 10), con Lucía y Tom, más uno de que dos peticiones no se pisan en `salidas/` y otro de que la imagen llega al registro. Los de la carta están en `test_cambio.py`, `test_carta.py`, `test_lectura_carta.py`, `test_imagen.py` y al final de `test_asistente.py`, con Qwen3-VL, LLM y cambio de mentira. `tests/carta_preparada_qwen.json` es lo que tiene que devolver Qwen3-VL con la carta preparada. Los del plato, en `test_plato.py`. Los de ¿dónde estoy? están en `test_donde.py` y los del control en `test_owl.py`, `test_vectores.py` y `test_control.py`. Los de los cuadernos, en `test_partes.py`, `test_exportar.py` y `test_cuadernos.py`, y los de las comparaciones, en `test_comparar_plato.py` y `test_comparar_lectura.py`.

### La carta sin sustos, pieza a pieza

> Como viajero que no entiende la carta de un restaurante, quiero mirarla con las gafas y preguntar «¿Qué puedo pedir?» para saber de un vistazo qué puedo comer, cuánto me cuesta en mi moneda y qué es típico del sitio, sin jugarme la salud.

Es la Historia 2, con 10 criterios. Están en `openspec/specs/carta/`.

**El recorrido.** Cuando el clasificador elige `carta` y llega una foto, `atender` llama a `ver_carta`:

```
 foto ─► Qwen3-VL ─► JSON ─► ¿vale? ─► qué dice ─► color ─► foto marcada + recomendación por voz
         (la foto    (platos, (algún    cada plato  (reglas   (salidas/<audio>_<foto>.jpg)
         entera)     precios, precio)   (números,   en código) + «Confírmalo con el camarero»
                     cajas)             dieta)
```

**1. El modelo copia** (`lectura_carta.py`, cambio `carta-qwen-vl`). Qwen3-VL-4B-Instruct mira la foto entera y devuelve un JSON con el idioma y la moneda de la carta y, por cada plato, el nombre, el precio, los alérgenos tal como están escritos, la descripción, si es vegetariano (sí, no o no dice) con el ingrediente que lo decide y su caja en la foto, de 0 a 1000. Si el precio está una vez por sección, lo repite en cada plato. Se carga en float16 (la T4 no tiene bfloat16) solo al pedir la carta y se libera al acabar, también si falla, porque ocupa unos 9 GB. Si la respuesta llega al máximo de 6.000 tokens y se corta, Unlost se queda con los platos que llegaron enteros y lo apunta. **Por qué.** Con fotos reales, EasyOCR mezclaba columnas, no llevaba el precio de la sección a cada plato, no leía las leyendas de 8 píxeles y pegaba a un plato palabras de otro. Rione 13 tiene 56 platos: Qwen3-VL lee 55, todos con su precio, porque se corta en el máximo de 6.000 tokens. El 15/12 se repite la comparación con el código de ahora en `cuadernos/comparar_lectura.ipynb` (cambio `comparar-lectura`, lo genera `scripts/hacer_comparar_lectura.py` con la lógica de `scripts/comparar_lectura.py`): EasyOCR con Qwen2.5 de 1.5B, 3B y 7B en 4 bits frente a Qwen3-VL de 2B y 4B, con la misma pregunta, las mismas reglas (`platos_de_la_respuesta` y `pintar`) y un modelo cargado cada vez. Con la carta preparada mide, para Lucía y Tom, platos leídos, colores bien, verdes falsos y precios bien, y por lector la carga, la lectura y la memoria de GPU. Rione 13 se mira a ojo en la foto marcada. **Resultado (15/12, T4).** Qwen3-VL-4B es el único sin verdes falsos: 6 de 7 colores con los dos perfiles (no ve el «(9)» de los carciofi, que salen grises) y 55 de los 56 platos de Rione 13 con precio, porque se corta en los 6.000 tokens. EasyOCR + Qwen2.5-1.5B y Qwen3-VL-2B dejan a Tom el tiramisú al pistacchio en verde, el 3B se inventa las listas de alérgenos y el 7B escribe los precios con coma (JSON que no vale) y se queda sin memoria con Rione 13. El ejecutado está en `evidencias/comparar_lectura.ipynb` y la tabla, en la sección 7 del cuaderno de entrega.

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
| 🔴 Rojo | La carta dice que lleva algo que no puede comer | Bucatini all'amatriciana, «guanciale» y «(1, 3, 7)» |
| ⚪ Gris con «?» | La carta no aclara un alérgeno o la dieta | Tagliatelle ai funghi, sin nada del gluten. Debajo, «Questo piatto contiene glutine?» |
| 🟢 Verde | Puede comerlo y no pasa de su presupuesto | Cacio e pepe, alérgenos «7», vegetariano, 12 € |
| 🟡 Amarillo | Puede comerlo pero se pasa | Risotto ai carciofi, «(7, 9)», 18 € |

La pregunta al camarero sale de frases fijas en seis idiomas (y en inglés para los demás), porque afecta a la salud y no queremos que el LLM la traduzca mal.

**6. El precio en tu moneda** (`cambio.py`). Se pide el cambio del día a **Frankfurter** (tipos del Banco Central Europeo, gratis y sin clave, comprobado el 07/12). Si no responde, se usa una tabla fija con su fecha y Unlost sigue funcionando. El registro apunta si el cambio salió de la web o de la tabla. Se ve como «12 € ≈ 10,01 £». Tom tiene 12 £ por plato, unos 14,40 €, así que con la misma carta que Lucía le salen platos amarillos.

**7. La recomendación por voz** (`carta.py`). Los verdes salen numerados en la foto y en la voz. La voz dice **como mucho 3** y cuenta los demás («Hay 41 más en verde en la foto»), porque leer 44 platos por voz no lo escucha nadie (Tom con Rione 13, 13/12). Qwen solo responde cuáles son típicos de la cocina del país del idioma de la carta (it → italiana), y esos van primero, con «típico de Italia» o «a typical Italian dish». No se pregunta por el destino del perfil, porque a Tom, que va a Lisboa, le salió la amatriciana «typical of Lisboa» con una carta romana. Los demás van del más barato al más caro. Los tres llevan su porqué (vegetariano, sin gluten según la carta, el precio). Todo lo que se dice lo escribe el código, así que la voz nunca nombra un ingrediente (criterio 8). **Por qué así.** Al principio Qwen escribía una línea por plato y el código la filtraba (ingredientes, alérgenos, idioma, nombre repetido). Salieron «tonnarellis italianos con queso y pimienta» y «un plato típico de tonnarella», y en Colab casi todas acababan descartadas y la voz se callaba verdes. Con el recorte del código del 07/12, la frase pasó a escribirla el código.

> «Te recomiendo el 1, Tonnarelli cacio e pepe: es vegetariano y no lleva gluten según la carta, y cuesta 12 €. Si quieres ver cómo es alguno, dime su número. Confírmalo con el camarero antes de pedir.»

**8. La foto marcada** (`imagen.py`). Un recuadro del color de cada plato, en la caja que da Qwen3-VL, con su número y su precio, o solo con «?» si es gris (la pregunta para el camarero va en la tarjeta de la respuesta, porque en la foto los rótulos largos se amontonaban), en `salidas/<nombre del audio>_<nombre de la foto>.jpg`, para que la misma pregunta con varias cartas no se pise. Un plato sin caja válida sale en la voz y en el registro, pero no se pinta. `imagen.py` no sabe nada de cartas, así que lo pueden usar las demás funcionalidades.

**9. El plato que eliges** (`plato.py`, cambio `carta-plato`). Al acabar, Unlost pregunta si quieres ver alguno y guarda los verdes con su número (la pregunta pendiente). Si dices «el uno» o «the second one», el código saca el número de lo que oyó Whisper, sin pasar por el clasificador, y **SD 3.5 Medium** dibuja ese plato con su nombre y su descripción, sin los números de alérgenos, y con la franja «Imagen orientativa». La imagen nunca cambia un color ni dice nada de alérgenos. **Por qué SD 3.5.** Se compararon SD-Turbo, SDXL-Turbo y SD 3.5 Medium con los 7 platos de la carta preparada (ejecutado en [`evidencias/comparar_plato.ipynb`](../evidencias/comparar_plato.ipynb), y la cuadrícula en `docs/entrega/plato_modelos.jpg`). Es el único que reconoció los 7 y no pintó nada que la carta no dice. Tarda unos 15 s en dibujar frente a menos de 1 s de los Turbo (en el cuaderno, 56 s contando la carga del modelo, y 178 s la primera vez), pero solo se dibuja el plato que eliges. Va sin el codificador T5, que no cabe en la RAM de Colab gratis. **Por qué no una opción más en el clasificador.** «El 3» no significa nada sin la pregunta de antes, y una quinta opción en el modelo de 1,5B lo empeoraría.

**En el cuaderno de entrega** (`ejemplos/carta.json`). La carta preparada (`carta_preparada.png`, hecha por nosotros para que salgan los cuatro colores) con Lucía y con Tom, cada una seguida de su plato («El 1» y «The second one»), y `ver_ejemplo` compara plato a plato el color que sale con el esperado (✓ o ✗). Después Da Enzo, Rione 13 con Tom y el cartel del metro (criterio 9). En «Alternativas evaluadas», las tres formas de leer la carta que probamos antes de Qwen3-VL, la comparación de lectores del 15/12 y la de los modelos que dibujan el plato. Métricas: WER, matriz de colores de la preparada (6 de 7 con cada perfil) y precision y recall del verde. Voglia di Pizza y Mama Eat están en `evidencias/2-carta.ipynb`.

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

**2. ¿Se fía? Por la distancia, no por la probabilidad** (`duda`). La probabilidad sale siempre entre 0,006 y 0,038, porque GeoCLIP la reparte entre los 100.000 puntos, así que no dice nada. Lo que sí dice algo es si los 3 puntos caen juntos. Si alguno de los otros dos está a más de **25 km** del primero (fórmula del haversine), Unlost duda, dice que no está seguro y pide una foto de algo reconocible, sin nombrar ningún sitio. 25 km es el tamaño de un área metropolitana. Con 10 dudaría dentro de la misma ciudad, y con 50 dejaría pasar Madrid y Alcalá, que están a 30 km. En Colab (08/12) la duda no saltó en ninguna foto, porque los 3 puntos salen siempre juntos, y los 25 km no se tocaron.

**3. Del punto al nombre, con Nominatim** (`nombre_del_punto`). Es el buscador de OpenStreetMap. Se le pasan las coordenadas y el idioma del perfil y devuelve la ciudad y el barrio («Estás en Roma, cerca de Municipio Roma I.» para Lucía con el Panteón). «Cerca de» es el barrio y nunca el monumento, porque GeoCLIP se equivoca en uno o dos km y decir el sitio más cercano sonaría preciso y sería falso. Si Nominatim falla, Unlost dice «Estás aquí.» con el mapa, y el registro apunta por qué. **Por qué sin reserva sin conexión.** Se pensó en `reverse_geocoder` para decir al menos la ciudad sin red, y se quitó, porque la voz con gTTS también necesita internet y sin red Unlost no habla igualmente. Era una dependencia y un camino de código más para nada. **Por qué no Qwen.** Se inventaría qué hay en esas coordenadas, y el LLM no decide.

**4. La frase y el mapa.** La frase es una plantilla del idioma, no de cada sitio («Estás en {ciudad}, cerca de {zona}.»), y un test comprueba que `donde.py` no nombra ninguna ciudad ni monumento (criterio 6). El mapa lo pinta `staticmap` con el fondo de OpenStreetMap y los 3 puntos, el primero en rojo y encima. Sale también cuando duda, para que se vea por qué. Si no se puede pintar, la voz sale igual.

**5. Con vídeo** (cambio `donde-video`). Se saca un fotograma por segundo, como mucho 10, y GeoCLIP da el punto más probable de cada uno. El centro es el fotograma que tiene más puntos a 25 km o menos. Si coinciden **más de la mitad**, Unlost habla de ese centro. Si no, duda. No se hace la media de los puntos, porque entre dos ciudades lejanas caería en el mar.

**6. El registro** gana un bloque `donde` con los 3 puntos y su probabilidad, la distancia mayor, si dudó y por qué, la ciudad y la zona o por qué no hay nombre, y el mapa o por qué no lo hay (criterio 7).

**En el cuaderno de entrega** (`ejemplos/donde.json`). Seis casos, cada foto con su autor y su licencia: el Panteón (Lucía), y tres sitios nuestros que no están en internet, una azotea de Callao en Madrid, la ladera de Tâmpa en Brașov y el castillo de San Fernando (Alicante), con una foto y con un giro en vídeo desde el mismo sitio cortado en dos mitades (pinos y cielo, y la ciudad y el mar). `ver_ejemplo` enseña la foto, el mapa y a cuántos km del sitio real cae el punto. Las coordenadas reales solo las usa el cuaderno, Unlost no las conoce. Métricas: aciertan 3 (Panteón 0,6 km, Callao 0,2 y castillo 1,0), las dos mitades del vídeo dudan y Brașov falla sin dudar (cae en Lecco, a 1.256 km). Trevi (2,2 km), el Vicolo del Cedro (0,3 km) y Alfama con Tom están en `evidencias/3-donde.ipynb`.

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

**4. Emparejar y decidir, con reglas** (`control.py`). Primero las parejas más parecidas, uno a uno (si había dos móviles y vuelve uno, el otro falta). Verde desde **0,45**, rojo por debajo de **0,35** y gris en medio («compruébalo»). Los umbrales salen de nuestra bandeja: en la prueba del 09/12 (el comentario de `control.py`) lo que estaba dio de 0,48 a 0,98 y lo que faltaba, de 0,18 a 0,27. En `evidencias/4-control.ipynb` el mínimo de lo que estaba fue 0,46, y en las dos bandejas del cuaderno de entrega, 0,51, con 0 para lo que faltaba. Un trozo rojo metido en un objeto verde pasa a gris, porque OWLv2 no corta igual las dos fotos. Mejor «comprueba el mando» que «lo tienes todo» por error.

**5. Lo que dice.** Frases fijas de `FRASES_CONTROL` en español y en inglés, cada objeto nombrado una vez con su peor estado, y el aviso de los líquidos si hay una botella. La foto se endereza (las del móvil salían tumbadas) y se marca en `salidas/`.

**En el notebook** (`ejemplos/control.json`). Dos parejas de fotos de una bandeja nuestra, lado a lado y con la tabla de parecidos (lo esperado frente a lo que sale en cada objeto). Pareja 1: antes nombra los 7 objetos y después dice «Te faltan las llaves y el mando del coche». Pareja 2: «Lo tienes todo», con las llaves y los dos trozos del mando justos (0,53, 0,53 y 0,51).

**Lo que no hace.** Los umbrales salen de una sola bandeja. No sabe cuál de dos objetos iguales ha vuelto. Solo reconoce los objetos de su lista.

---

## 5. Guion de la defensa

El profesor corrige con el cuaderno abierto y pregunta «¿por qué este y no otro?». Seguimos el cuaderno de entrega celda a celda: en cada sección, lo que decimos y las preguntas que puede hacer, con la respuesta corta y lo que abrimos para enseñarla. El «Mapa del cuaderno» (segunda celda) sirve para saltar a cada sección.

**Estado (16/12).** Las tres funcionalidades y la base están probadas en Colab (T4), con sus cuadernos ejecutados en `evidencias/` y las dos comparaciones de modelos de la carta. El cuaderno de entrega se ejecutó entero el 15/12 (45 celdas de código, sin errores) y está en `entrega/unlost.ipynb` con sus salidas. `scripts/exportar_notebook.py` lo sobrescribe sin salidas, así que si solo cambia el texto se regenera y se le injertan las del ejecutado. Si cambia `unlost/`, hay que volver a ejecutarlo.

### Portada y 1. Evolución del proyecto

**Decimos**
- Unlost es un asistente de viaje para gafas de realidad aumentada. Entra audio, una foto o un vídeo y el perfil. Sale la imagen marcada, la voz y una línea en `registro.jsonl` con el porqué.
- Cambió con cada seguimiento: el timo y los paneles se cayeron, la cinta salió en la S3 y SD 3.5 entró por su sugerencia.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Por qué quitasteis la cinta? | Repetía OWLv2 + CLIP del control. En la S3 nos recomendó tres funcionalidades muy distintas antes que cuatro regulares. El vídeo pasó a ¿Dónde estoy? | «1. Evolución del proyecto» |
| ¿Qué corre en local y qué no? | Los ocho modelos corren en la T4. Salen a internet solo gTTS (lo validó el profesor), el cambio de moneda (con una tabla fija de reserva) y Nominatim | La portada y `unlost/cambio.py` |
| ¿Dónde están los anexos que pedí en la S3? | Dentro de cada parte, en «Alternativas evaluadas», justo después de sus ejemplos. Cada una lleva los modelos que probamos, sus cifras y por qué elegimos uno, y enlaza a su cuaderno ejecutado de `evidencias/`. Los pusimos al lado de la funcionalidad que deciden para que la pregunta «¿por qué este?» se conteste sin saltar al final | «Alternativas evaluadas» de la 6, la 7, la 8 y la 9 |
| ¿Por qué casi todo es visión? | Porque son gafas y lo natural es preguntar por lo que ves. Pero tras la S3 cuidamos que cada funcionalidad use un tipo de modelo distinto: un modelo de visión y lenguaje que lee, uno de difusión que dibuja, uno que relaciona fotos con coordenadas y un detector de vocabulario abierto con dos modelos de vectores. Toda petición pasa además por audio (Whisper y gTTS) y por un LLM de texto. Profundidad y 3D no las probamos | El pipeline de la portada |

### 2. Arquitectura

**Decimos**
- Whisper pasa la voz a texto, Qwen2.5 puntúa cada opción y, si ninguna llega a 0,7, Unlost pregunta.
- La regla de todo: los modelos interpretan y el código decide. Si falla, falla hacia el lado seguro (gris, duda).
- Qwen3-VL y SD 3.5 se cargan solo cuando hacen falta, porque no caben a la vez en la T4.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Dónde está la lógica del medio? | En el código que decide: el umbral del clasificador, el color de cada plato, la duda por distancia y el emparejamiento de la bandeja | `decidir` en `clasificador.py`, `color_del_plato` en `carta.py`, `duda` en `donde.py`, `control.py` |
| ¿Cómo sabéis que generaliza? | Nada está atado a los ejemplos: la carta usa los números del reglamento europeo, GeoCLIP sitúa cualquier foto y OWLv2 busca por nombre. Lo probamos con cartas reales, fotos nuestras y audios a ciegas | El párrafo «Generalización» |
| ¿Qué tiene que ver con la asignatura? | Es el pipeline del asistente de voz de la U6 (ASR, comprensión, acción y TTS) sobre una capa de realidad aumentada (U7) | La tabla «Lo de clase» de la §4 de esta guía |

### 3. Metodología

**Decimos**
- Cada funcionalidad empezó como una historia con criterios, y de ahí salieron la spec, el diseño y las tareas, con OpenSpec. Una tarea, su test y su commit.
- El cuaderno no se escribe a mano: lo genera `scripts/exportar_notebook.py` desde `unlost/`, así que el código que corre es el que pasa los tests.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Por qué `.py` y no el cuaderno directamente? | Para tener tests y un historial que se lee. Un script genera el cuaderno | `scripts/exportar_notebook.py` |
| ¿Cómo probáis sin GPU? | Cada modelo está detrás de una función pequeña, y en los tests se cambia por una de mentira. Así se prueba lo que decide nuestro código. Los modelos de verdad se prueban en Colab | `tests/test_asistente.py` |
| ¿Cómo se sigue un criterio hasta el código? | Criterio de la historia → escenario de la spec → test → función | `openspec/specs/` y su test |

### 4. Preparación y 5. Código fuente

**Decimos**
- La preparación solo deja Colab listo: el token de SD 3.5, instalar y pedir los ejemplos que falten.
- El código son los 14 archivos de `unlost/`, en el orden del pipeline. Abrimos el que haga falta para cada pregunta.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Dónde está el prompt del clasificador? | En `PREGUNTA` y `EJEMPLOS_PREGUNTA` | Celda `unlost/clasificador.py` |
| ¿Qué le preguntáis a Qwen3-VL? | Que copie la carta en JSON, sin traducir los alérgenos | `INSTRUCCIONES` en la celda `unlost/lectura_carta.py` |
| ¿Qué dice Unlost y quién lo escribe? | Frases fijas escritas por nosotros, en español y en inglés. La única línea que sale de un modelo es «típico de…» en la carta | `MENSAJES`, `FRASES_DONDE`, `FRASES_CONTROL` |

### 6. Comprensión de la petición

**Decimos**
- Whisper `small` con el idioma del perfil: sin idioma transcribió español como hebreo.
- No dejamos escribir al LLM. Miramos la probabilidad del primer token de cada opción y la softmax da seguridades que suman 1. Si la primera no llega a 0,7, pregunta.
- Whisper no falla ninguna palabra. Lo débil son las maletas, que se van al control con mucha seguridad.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Cómo sacáis la seguridad del LLM? | Pregunta cerrada con ocho frases resueltas, probabilidad del primer token de carta, control, donde y ninguna, y softmax | `logprobs_llm` y `puntuar_opciones` en `clasificador.py` |
| ¿Por qué 0,7? | Con 0,5, «¿Eres del Barça o del Madrid?» salía carta con 0,504, y el acierto más flojo daba 0,81 | Tabla de alternativas de la 6, fila del 03/12 |
| ¿Por qué hace falta «ninguna»? | La softmax siempre reparte entre las opciones que le damos. Sin «ninguna», una pregunta del tiempo acabaría en una funcionalidad | Celda «¿Qué tiempo hace mañana?» |
| ¿Y las maletas que salen control? | El modelo de 1,5B se equivoca muy seguro (de 0,77 a 0,99). No retocamos la pregunta para aprobar. Sin foto, el control solo pide mirar la bandeja, y queda en el registro | Métricas y límites de la 6 |
| ¿Por qué no un modelo mayor? | No lo medimos para el clasificador. En la carta, un LLM mayor no arregló nada, y la T4 tiene que dejar sitio a Qwen3-VL y SD 3.5 | Límites de la 6 |

### 7. Lectura de la carta

**Decimos**
- Qwen3-VL copia la carta en JSON y el código decide con los números del Reglamento (UE) 1169/2011 y el perfil. Lo que la carta no dice sale gris, nunca verde.
- Los mismos Bucatini salen rojos para Lucía y verdes para Tom.
- Comparamos cinco lectores: Qwen3-VL-4B es el único sin verdes falsos.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Por qué no OCR + un LLM? | Con OCR, el de 1,5B y el de 3B copian mal los alérgenos y dejan verdes falsos, y el de 7B no da un JSON válido. El texto suelto pierde las columnas | La tabla de lectores y la foto de los tres lectores |
| ¿Por qué no el VLM de 2B, que es más ligero? | Copia «1, 7» en todos los platos y a Tom le deja el tiramisú con pistacho en verde | La misma foto |
| ¿Qué es un verde falso? | Un plato en verde que la carta marca en rojo o gris. Es el error que puede hacer daño, y por eso es la columna que más pesa | Tabla de lectores |
| ¿Por qué salen grises los Carciofi? | Qwen3-VL no ve su «(9)» y sin números no sabemos si llevan gluten. Recall del verde 0,6, pero precision 1,0: lo verde siempre se puede pedir | Métricas de la 7 |
| ¿Y si a un plato le falta un número? | No lo vemos: a La gialla le falta el 8 y Tom la vería verde. Por eso Unlost siempre pide confirmarlo con el camarero | Límites de la 7 |
| ¿Por qué Rione 13 lee 55 platos y no 56? | La respuesta llega al máximo de 6.000 tokens y se corta. Nos quedamos con los platos completos | Celda «Rione 13 · Tom» |
| ¿Por qué «El 1» no pasa por el clasificador? | Sin la pregunta de antes no significa nada. Unlost guarda la pregunta pendiente y el código saca el número | 7.1 y `plato.py` |
| ¿Por qué SD 3.5 y no un Turbo? | Tarda unos 15 s en dibujar frente a menos de 1 s, pero reconoce los 7 platos y no pinta nada que la carta no diga | La cuadrícula de los tres modelos |
| ¿Tarda 15 s o 56 s? | Las dos cosas. 15 s es dibujar. Los 56 s del cuaderno cuentan también cargar el modelo en la T4 (178 s la primera vez, con la descarga) | Latencia de la 7 |
| ¿Por qué tarda tanto? | De 86 s a 440 s: es un modelo de 4B que ve la página entera en una T4 | Latencia de la 7 |
| ¿Ocupa 9 GB o 10,2 GB? | Las dos cosas. 9 GB son los pesos en float16 (unos 4.400 millones de parámetros por 2 bytes). 10,2 GB es el pico que mide `torch.cuda.max_memory_allocated` mientras lee, con los pesos más los tokens de la imagen y la caché de lo que va escribiendo. Los dos caben en los 15 GB de la T4 | Columna «GPU (GB)» de la tabla de lectores |

### 8. Localización

**Decimos**
- GeoCLIP da 3 puntos. Si alguno cae a más de 25 km del primero, Unlost duda. Si no, Nominatim da la ciudad y el barrio.
- Con vídeo, un fotograma por segundo (como mucho 10), y habla solo si coinciden más de la mitad.
- Acierta 3 de 6. Cuando da una ubicación, acierta 3 de 4. Brașov falla sin dudar.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Por qué no usar la probabilidad de GeoCLIP? | Sale entre 0,006 y 0,038 porque la reparte entre 100.000 puntos, y no separa aciertos de fallos | Alternativas de la 8 |
| ¿Por qué 25 km? | Es un área metropolitana. Con 10 dudaría dentro de una ciudad y con 50 juntaría Madrid y Alcalá | La misma tabla |
| ¿Y si acierta porque la foto está en su entrenamiento? | Por eso usamos también fotos y un vídeo nuestros, que no están en internet | Celdas de Callao y del castillo |
| ¿Qué aporta el vídeo? | Varios ángulos del mismo sitio. Pero si ningún fotograma tiene algo propio del sitio, duda, como en los vídeos del centro de Alicante | Las dos mitades del vídeo |
| ¿Por qué Brașov no duda? | Los 3 puntos caen juntos en Lecco. La regla de los 25 km no caza un error seguro | Celda de Brașov y métricas |

### 9. Control de seguridad

**Decimos**
- OWLv2 encuentra los objetos por su nombre, CLIP los nombra y DINOv2 compara antes y después. Verde desde 0,45, rojo bajo 0,35 y gris en medio.
- La primera pareja avisa de las llaves y el mando. La segunda no da falsas alarmas.
- Los 16 objetos salen con su color. Precision y recall del rojo, 1,0.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Por qué no el YOLO de clase? | No tiene cartera, llaves ni cargador. En la S2 el profesor aceptó un detector específico | Alternativas de la 9 |
| ¿Por qué tres modelos? | OWLv2 dice dónde hay algo pero se equivoca de nombre (llamó «headphones» al cinturón). CLIP pone el nombre y DINOv2 compara | La misma tabla |
| ¿Por qué DINOv2 y no CLIP para comparar? | Separa mejor lo que está de lo que falta (0,81 frente a 0,75). Aprende solo de imágenes y recoge la apariencia | La misma tabla |
| ¿De dónde salen 0,45 y 0,35? | De nuestra bandeja: lo que estaba dio 0,46 como mínimo en las evidencias (0,51 en las bandejas del cuaderno) y lo que faltaba, 0. El verde está justo por debajo del presente más bajo. Es una sola bandeja, y está en los límites | Alternativas y límites de la 9 |
| ¿Para qué el gris? | Para no dar por perdido lo dudoso. Mejor «comprueba el mando» que «lo tienes todo» por error | `control.py` |

### 10. Conclusiones

**Decimos**
- Las tres funcionalidades van de principio a fin en una T4 y dejan registro de por qué.
- Lo que más nos enseñó fue medir antes de cambiar de modelo.

| Puede preguntar | Respuesta corta | Abrimos |
|---|---|---|
| ¿Qué mejoraríais primero? | Un clasificador mayor, los umbrales del control con más bandejas y cartas en otros alfabetos | «10. Conclusiones» |

### Lo que dijo el profesor (S2 y S3)

#### En la S2 (03/12)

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

#### En la S3 (10/12)

Le pareció un trabajo serio e interesante, y no quitará nota por las limitaciones.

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

### Los modelos por dentro

Cada modelo, para contarlo sin leer. Qué entra, qué sale, cómo funciona por dentro, cómo se entrenó y por qué este y no otro. Debajo, las preguntas que puede hacer con su respuesta corta. Las cifras del entrenamiento son las de cada artículo o ficha del modelo, no las medimos nosotros.

Casi todos se parecen por dentro. Son un **transformer**, que parte la entrada en trozos (palabras, cuadrados de la imagen o ventanas del audio), convierte cada trozo en un vector y deja que cada trozo mire a los demás (la *atención*) para entenderlo en su contexto. Lo que cambia es qué entra, qué sale y con qué se entrenó.

#### Whisper `small` (oír)

| | |
|---|---|
| Entra | El audio de la pregunta y el idioma del perfil |
| Sale | El texto de lo que oyó |
| Por dentro | Pasa el audio a 16 kHz, lo corta en ventanas de 30 s y lo convierte en un espectrograma (una imagen de qué frecuencias suenan en cada momento). Un codificador lo lee entero y un decodificador escribe el texto token a token. Antes del texto van unos tokens fijos con el idioma y la tarea («español», «transcribir»), y por eso le pasamos el idioma: sin él lo adivina, y adivinó hebreo |
| Entrenado | Por OpenAI con 680.000 horas de audio de internet con su transcripción, en muchos idiomas. Es supervisado «débil», porque esas transcripciones no las revisó nadie una a una. `small` tiene unos 244 millones de parámetros |
| Por qué este | `base` escribió «¿Qué hayan la imagen?». Con `small` el WER sale 0 % en la base y 6,7 % en la carta (solo «El Uno» por «El 1», que el código entiende igual), así que no hace falta uno mayor, que ocuparía más GPU y tardaría más |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Qué es el WER? | Las palabras mal oídas (cambiadas, sobrantes o que faltan) entre las palabras de la frase. 0 % es que no falló ninguna |
| ¿Por qué pasarle el idioma? | Porque si no lo detecta él con el principio del audio, y con una frase corta se equivoca. El perfil ya lo dice |
| ¿Por qué no `medium` o `large`? | `small` solo falla «El Uno» por «El 1», que el código entiende igual. Uno mayor solo gastaría memoria que necesitan Qwen3-VL y SD 3.5 |

#### Qwen2.5-1.5B-Instruct (entender qué pide)

| | |
|---|---|
| Entra | La pregunta cerrada, con ocho frases resueltas y la frase que oyó Whisper |
| Sale | No le dejamos escribir. Sacamos la probabilidad que da al primer token de `carta`, `control`, `donde` y `ninguna`, y la softmax la convierte en cuatro porcentajes que suman 1 |
| Por dentro | Un transformer que solo decodifica. Lee todos los tokens y, para el siguiente, da una puntuación a cada token de su vocabulario. Nosotros miramos solo las cuatro que nos interesan, en una sola pasada |
| Entrenado | Primero a predecir el siguiente token con billones de tokens de texto (unos 18 billones, según Qwen). Después, la versión *Instruct* se ajustó con ejemplos de instrucciones y respuestas y con preferencias humanas, para que siga órdenes |
| Por qué este | Es pequeño (unos 1.500 millones de parámetros), cabe junto a los demás y contesta en 0,4 s. Frente a las alternativas, las palabras clave no entienden otras formas de pedirlo, pedirle un JSON con su seguridad hace que se la invente, y un clasificador NLI sería otro modelo en la T4 para lo mismo |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Qué es un token? | Un trozo de palabra. `control` es un token y `preparar` eran tres |
| ¿Qué hace la softmax? | Pasa las cuatro puntuaciones a porcentajes que suman 1, para poder compararlos con el umbral de 0,7 |
| ¿Lo habéis reentrenado? | No. Lo usamos tal cual, y le enseñamos la frontera con ocho ejemplos en la pregunta (*few-shot*) |

#### gTTS (hablar)

| | |
|---|---|
| Entra | El texto de la respuesta y el idioma del perfil |
| Sale | Un MP3 en `salidas/` |
| Por dentro | No es un modelo que corra en Colab. Es una librería que manda el texto al servicio de voz de Google Translate y guarda el audio que devuelve |
| Entrenado | Por Google. No lo sabemos ni lo necesitamos, porque no lo cargamos nosotros |
| Por qué este | Es el del cuaderno del profesor y él lo validó aunque use internet. Hablar es lo básico y no puntúa, y no ocupa GPU. No comparamos otro |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿No tenía que ir todo en local? | El profesor aceptó gTTS. Si falla, Unlost devuelve la respuesta escrita y apunta el error en `error_voz` |
| ¿Por qué no un TTS local? | Sería otro modelo en la T4 para una pieza que no puntúa, y gTTS ya habla bien los idiomas del perfil |

#### Qwen3-VL-4B-Instruct (leer la carta)

| | |
|---|---|
| Entra | La foto entera de la carta y las instrucciones (`INSTRUCCIONES`) |
| Sale | Un JSON con el idioma y la moneda de la carta y, por plato, el nombre, el precio, los alérgenos tal como están, la descripción, si es vegetariano con el ingrediente que lo decide y su caja en la foto (de 0 a 1000) |
| Por dentro | Un codificador de visión (un ViT) parte la foto en cuadrados pequeños, a su resolución real, y convierte cada uno en un vector. Esos vectores entran en el LLM como si fueran tokens de texto, junto a las instrucciones, y el LLM escribe el JSON token a token. Por eso ve la maquetación, las columnas y los números pequeños, que el OCR perdía |
| Entrenado | Primero a relacionar imágenes y texto con muchísimos pares, documentos, texto en fotos (OCR) y cajas de objetos. Después, como el de 1,5B, con instrucciones y preferencias |
| Por qué este | Lo medimos el 15/12 contra EasyOCR + Qwen2.5 de 1,5B, 3B y 7B y contra Qwen3-VL-2B. Es el único sin verdes falsos con los dos perfiles. Cabe en float16 en la T4 y solo se carga mientras lee |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Por qué tarda tanto con Rione 13? | Una página grande da miles de cuadrados, y el modelo escribe un JSON de 55 platos token a token. La lectura es lo lento, no la carga |
| ¿Qué son las cajas de 0 a 1000? | La posición del plato en la foto, en proporción y no en píxeles, así vale para cualquier tamaño. `imagen.py` la pasa a píxeles para pintar el recuadro |
| ¿Por qué float16 y no 4 bits? | La T4 no tiene bfloat16 y en float16 ya cabe (9 GB). Los 4 bits añaden una dependencia sin necesidad |

#### SD 3.5 Medium (dibujar el plato)

| | |
|---|---|
| Entra | Una frase con el nombre y la descripción del plato, sin alérgenos |
| Sale | Una imagen de 512 × 512 con la franja «Imagen orientativa» |
| Por dentro | Es un modelo de difusión. No dibuja de golpe. Empieza con ruido en un espacio comprimido (el *latente*) y en 40 pasos lo va limpiando hacia una imagen que encaje con la frase. Un transformer (MMDiT, de unos 2.500 millones de parámetros) decide en cada paso cuánto ruido quitar, mirando a la vez la imagen y la frase. Dos codificadores CLIP convierten la frase en vectores, y al final un decodificador (el VAE) pasa el latente a píxeles. Trae un tercer codificador de texto, el T5, que quitamos porque no cabe en la RAM de Colab gratis |
| Entrenado | Por Stability AI con muchísimas imágenes con su descripción. Se les añade ruido y el modelo aprende a quitarlo sabiendo la descripción. Así, partiendo de ruido puro, acaba en una imagen nueva |
| Por qué este | Lo comparamos con SD-Turbo y SDXL-Turbo con los 7 platos. Es el único que reconoce los 7 y no pinta nada que la carta no dice. Tarda 15 s frente a menos de 1 s, pero solo se dibuja el plato que eliges. FLUX.1-schnell no cabe en la T4 y Sana pide bfloat16 |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Por qué los Turbo son tan rápidos? | Están destilados para hacerlo en uno o pocos pasos en vez de 40. A cambio, entienden peor la frase |
| ¿Qué pierde sin T5? | Los dos CLIP leen hasta 77 tokens, y nuestras frases de plato son más cortas, así que para esto basta |
| ¿Puede la imagen engañar al viajero? | Es orientativa. Nunca cambia un color ni dice nada de alérgenos, y la frase no lleva los números |

#### GeoCLIP (¿dónde estoy?)

| | |
|---|---|
| Entra | Una foto, o cada fotograma del vídeo |
| Sale | Los 3 puntos (latitud y longitud) más probables, con su probabilidad |
| Por dentro | Tiene dos codificadores. Uno convierte la foto en un vector, con el CLIP ViT-L/14 congelado y unas capas suyas encima. El otro convierte unas coordenadas en un vector del mismo tamaño, mirándolas a varias escalas (continente, región, ciudad). Para situar una foto, compara su vector con los de una galería de 100.000 puntos de la Tierra y se queda con los más parecidos |
| Entrenado | Con unos 4,7 millones de fotos de Flickr con su GPS (MP-16), de forma contrastiva. A cada foto se le acerca el vector de su sitio y se le alejan los de otros sitios. Es la idea de CLIP, con coordenadas en vez de texto |
| Por qué este | Da coordenadas y no un nombre, así que lo que dice se puede medir en km y pintar en un mapa. Pedírselo a Qwen3-VL daría un nombre que se puede inventar, sin forma de saber si duda. Leer el GPS o el EXIF de la foto sería ingeniería y no IA, lo que el profesor pidió evitar en la S2. No comparamos otro geolocalizador |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Por qué la probabilidad sale tan baja? | Se reparte entre los 100.000 puntos de la galería, y en nuestras fotos no pasó de 0,038. Por eso la duda sale de la distancia entre los 3 puntos |
| ¿Por qué falla con Brașov? | Una ladera con árboles se parece a muchos sitios, y los 3 puntos cayeron juntos en Lecco. Si el modelo se equivoca seguro, la regla de los 25 km no lo caza |
| ¿Qué tiene que ver con CLIP? | Usa el codificador de imagen de CLIP y su forma de entrenar, pero empareja fotos con coordenadas en vez de con frases |

#### OWLv2 (dónde hay objetos en la bandeja)

| | |
|---|---|
| Entra | La foto de la bandeja y la lista de textos de `BUSCAR` («a phone», «a wallet», «keys»…) |
| Sale | Cajas con el texto que más se parece y su puntuación, desde 0,15 |
| Por dentro | Parte de CLIP (ViT-B/16). La foto se parte en cuadrados, y cada cuadrado propone una caja y un vector de qué hay dentro. Cada texto pasa por el codificador de texto de CLIP, y la puntuación de cada caja es cuánto se parece su vector al del texto. Por eso busca cualquier cosa que se pueda nombrar, sin una lista cerrada de clases |
| Entrenado | OWL-ViT se entrenó a partir de CLIP con bases de datos de detección con cajas. OWLv2 se autoentrenó después con miles de millones de fotos de internet que un detector anterior etiquetó solo (pseudoetiquetas). La versión `ensemble` mezcla los pesos de los dos entrenamientos |
| Por qué este | El YOLO de clase no tiene cartera, llaves ni cargador. OWLv2 los busca por su nombre sin entrenar nada |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Qué es vocabulario abierto? | Que las clases no están fijas al entrenar. Le das un texto y busca eso |
| Si busca por nombre, ¿para qué CLIP? | Encuentra bien dónde hay algo, pero se equivoca de nombre, y llamó «headphones» al cinturón. Usamos sus cajas y el nombre lo pone CLIP |
| ¿Por qué no su puntuación para saber si un objeto falta? | Daba casi 1 a las llaves también cuando no estaban |

#### CLIP ViT-B/32 (qué es cada objeto)

| | |
|---|---|
| Entra | El recorte de cada caja de OWLv2 y los textos de `BUSCAR` |
| Sale | El texto que más se parece al recorte, que es el nombre del objeto |
| Por dentro | Dos codificadores, uno de imagen (un ViT que parte la foto en cuadrados de 32 píxeles) y otro de texto, que dan vectores del mismo tamaño. Se mide el parecido (coseno) entre el recorte y cada texto |
| Entrenado | Por OpenAI con 400 millones de pares de imagen y texto de internet, de forma contrastiva. Cada imagen se acerca a su texto y se aleja de los demás del lote. Así aprende a clasificar cualquier cosa sin entrenarlo para ella (*zero-shot*) |
| Por qué este | Es el modelo de clase que relaciona imagen y texto, y el profesor nos animó en la S2 a sacarle partido. Corrige los nombres de OWLv2 |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Qué es *zero-shot*? | Clasificar en clases que no vio al entrenar, escribiendo su nombre como texto |
| ¿Por qué no CLIP también para comparar antes y después? | Lo probamos. DINOv2 separa mejor lo que está de lo que falta (0,81 frente a 0,75) |

#### DINOv2 `small` (si es el mismo objeto)

| | |
|---|---|
| Entra | El recorte de cada objeto, antes y después |
| Sale | Un vector por recorte. Su parecido decide verde (desde 0,45), gris o rojo (bajo 0,35) |
| Por dentro | Un ViT pequeño (ViT-S/14, unos 21 millones de parámetros) que solo mira imágenes, sin texto. Su vector resume la apariencia, el color, la forma y la textura |
| Entrenado | Por Meta, autosupervisado, sin etiquetas. Un modelo «alumno» aprende a dar el mismo vector que un «profesor» para distintos recortes y versiones de la misma foto, con unos 142 millones de imágenes elegidas. La versión `small` se destiló de la grande |
| Por qué este | Frente a CLIP, separa mejor lo que está de lo que falta (0,81 frente a 0,75). CLIP aprendió a emparejar imagen y texto, y dos carteras distintas le parecen «una cartera». DINOv2 se fija en cómo es esa cartera |

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Qué es autosupervisado? | Aprende de las propias imágenes, sin que nadie las etiquete |
| ¿Por qué el parecido coseno? | Mide si dos vectores apuntan al mismo sitio, sin importar su tamaño. 1 es igual y 0 es nada que ver |

#### Por qué no YOLO

YOLO es un detector de **vocabulario cerrado**. Ve la foto una sola vez, la parte en una rejilla y cada celda predice cajas y una de las clases con las que se entrenó. El de clase viene entrenado con COCO, 80 clases de objetos cotidianos. Tiene móvil, botella y portátil, pero no cartera, llaves, cargador, cinturón ni pasaporte. Para que los viera habría que reentrenarlo con cientos de fotos etiquetadas a mano. OWLv2 los encuentra con solo escribir su nombre. Es más lento (alrededor de 1 s por bandeja con los tres modelos), pero en el control no hace falta tiempo real. En la S2 el profesor aceptó un detector específico.

| Puede preguntar | Respuesta corta |
|---|---|
| ¿Y si reentrenáis YOLO con vuestras fotos? | Haría falta un conjunto etiquetado de cada objeto, y solo serviría para esa lista. OWLv2 cambia de objeto cambiando un texto |
| ¿YOLO no es más rápido? | Sí, y vale para vídeo en tiempo real. Aquí se miran dos fotos, así que pesa más que encuentre lo que buscamos |

---

## 6. Cómo estudiarlo (antes de la defensa)

Unas dos horas. El objetivo es poder explicar con tus palabras qué hace cada pieza y por qué está así.

### Paso 1 · Prepara el entorno (10 min)

```bash
git clone https://github.com/ra-and5/unlost.git
cd unlost
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -v        # tienen que salir 462 passed y 2 skipped (16/12)
git log --oneline                     # la historia del proyecto, una tarea por commit
```

### Paso 2 · Lee el qué (20 min)

1. Las secciones 1 a 3 de esta guía y el «Mapa del cuaderno» del cuaderno de entrega.
2. `openspec/changes/archive/2026-12-04-base-unlost/proposal.md` (qué y por qué).
3. `openspec/changes/archive/2026-12-04-base-unlost/specs/eleccion-funcionalidad/spec.md`, que tiene los criterios 1 a 6 escritos como escenarios.

### Paso 3 · Lee el código en orden (40 min)

Lee la §4 con cada archivo abierto, en su orden: la base (`perfil.py`, `registro.py`, `voz.py`, `clasificador.py` empezando por `decidir`, y `atender` en `asistente.py`), la carta, ¿dónde estoy? y el control. De cada archivo, contesta tres preguntas. **¿Qué entra? ¿Qué sale? ¿Qué decide?** Después, abre `tests/test_asistente.py` y busca el test de cada criterio.

### Paso 4 · Rómpelo a propósito (15 min)

Es la mejor forma de entender qué protege cada test.

```bash
# En unlost/clasificador.py cambia UMBRAL = 0.7 por UMBRAL = 0.95 y ejecuta
.venv/bin/python -m pytest -v
# Mira qué tests fallan y por qué. Después deshaz el cambio
git checkout unlost/clasificador.py
```

Prueba también a cambiar una frase de `MENSAJES` o a quitar `language=idioma` en `voz.py`.

### Paso 5 · Practica el guion en voz alta (30 min)

Con el cuaderno de entrega abierto, recorre el guion de la §5 sección a sección. Di lo de «Decimos» sin leerlo y contesta cada pregunta abriendo la celda o el archivo que pone.

---

## 7. Cómo seguir

### Lo que falta (16/12)

La entrega está hecha y el zip, entregado en Moodle, con el cuaderno ejecutado de `entrega/unlost.ipynb`. El repo es público desde hoy, tras la revisión de #29. Falta estudiar el guion de la §5 para la defensa del 17/12. Después de la defensa, el guion sale de esta guía y el README pasa a ser bilingüe, con su versión en inglés en otro PR.

### Cómo es el cuaderno de entrega

Tiene la forma del cuaderno de la asignatura (`Practica_HCI.ipynb`), porque el profesor corrige con él. Su segunda celda, «Mapa del cuaderno», dice qué hace cada sección, qué celdas de código tiene y de qué archivo sale. Cada parte empieza con `## N. Qué hace (Modelo)` y lleva sus ejemplos plegados, «Alternativas evaluadas» con sus cifras en tablas, sus métricas y sus «Límites». Las imágenes van en base64 dentro del texto, porque Colab pierde los adjuntos. Lo monta `scripts/exportar_notebook.py` con las piezas de `scripts/partes/`, y un test comprueba esa forma. Nada sin dato: lo que no se midió no sale.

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

## 8. Glosario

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
