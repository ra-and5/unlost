<div align="center">

# Unlost

### *Never lost in translation*

**Asistente de viaje multimodal para gafas de realidad aumentada.**
Mira lo que tienes delante, escucha lo que pides y te contesta en voz y con la imagen marcada, pensando en tu perfil.

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ra-and5/unlost/blob/main/entrega/unlost.ipynb)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-Hugging%20Face-EE4C2C?logo=pytorch&logoColor=white)
![Tests](https://img.shields.io/badge/tests-462%20en%20verde-2ea44f)
![OpenSpec](https://img.shields.io/badge/planificado%20con-OpenSpec-6f42c1)
![GPU](https://img.shields.io/badge/Colab-T4%20gratis-F9AB00?logo=googlecolab&logoColor=white)

<img src="docs/readme/carta_lucia.jpg" alt="La carta marcada para Lucía, celíaca y vegetariana" height="420">&nbsp;
<img src="docs/entrega/control_sin_llaves.jpg" alt="La bandeja del control con las llaves y los mandos en rojo" height="420">

<sub>A la izquierda, la carta que ve Lucía (celíaca y vegetariana, 15 € por plato). A la derecha, la bandeja al recogerla, con lo que falta en rojo.</sub>

</div>

---

Práctica del bloque 3 de **Interacción Persona-Máquina** (Grado en Ingeniería en Inteligencia Artificial, Universidad de Alicante, curso 2026-2027).

## Por qué lo hicimos

Cuando viajas a un país cuyo idioma no conoces, lo difícil no es traducir. Lo difícil es saber si puedes comer ese plato con tu alergia, si te dejas algo en la bandeja del control mientras te meten prisa o dónde estás cuando el móvil no tiene cobertura. Las herramientas que ya existen traducen o reconocen objetos, pero no saben quién eres. Unlost conoce tu perfil y responde pensando en ti.

## Qué hace

El viajero habla en su idioma, las gafas miran y Unlost decide qué le están pidiendo. Si no está seguro, pregunta en vez de adivinar.

| | Le preguntas | Te responde |
|---|---|---|
| 🍝 **La carta sin sustos** | «¿Qué puedo pedir?», mirando una carta en cualquier idioma | Cada plato recuadrado en 🟢 se puede, 🟡 se pasa del presupuesto, 🔴 no se puede o ⚪ la carta no lo dice (con la pregunta para el camarero en su idioma), y el precio en tu moneda. Por voz, lo que puedes pedir. Si dices el número de un plato, te lo dibuja |
| 🗺️ **¿Dónde estoy?** | «¿Dónde estoy?», con una foto o un vídeo corto | La ciudad y el barrio, sacados solo de la imagen y sin GPS, y un mapa. Si los puntos más probables caen lejos unos de otros, dice que no está seguro y pide otra foto |
| 🛂 **El control de seguridad** | «¿Está todo en la bandeja?», al dejarla en el escáner y al recogerla | Cada objeto en verde si sigue ahí y en rojo si falta, y un aviso por voz de lo que te dejas |

### Así responde

Salidas reales del cuaderno ejecutado en Colab, sin retocar.

**La carta.** Lucía pregunta «¿Qué puedo pedir?» con la carta de arriba y Unlost contesta
> «Te recomiendo el 1, Tonnarelli cacio e pepe: es vegetariano y no lleva gluten según la carta, y cuesta 12 €. Si quieres ver cómo es alguno, dime su número. Confírmalo con el camarero antes de pedir.»

Las Tagliatelle salen grises porque la carta no aclara el gluten, y los Carciofi porque Qwen3-VL no lee su «(9)». Unlost le da la pregunta en italiano para el camarero («Questo piatto contiene glutine?»). Los mismos Bucatini que a ella le salen rojos a Tom, alérgico a los frutos secos, le salen verdes. Luego Lucía dice «El 1» y SD 3.5 Medium lo dibuja.

<p align="center"><img src="docs/readme/plato_tonnarelli.jpg" alt="Imagen orientativa de los Tonnarelli cacio e pepe" width="300"></p>

**¿Dónde estoy?** Una foto nuestra desde una azotea de Callao, que no está en internet. GeoCLIP pone el punto más probable a 0,2 km del sitio real.
> «Estás en Madrid, cerca de Palacio.»

<p align="center"><img src="docs/readme/donde_callao.jpg" alt="La foto desde Callao y el punto de GeoCLIP en el mapa" width="720"></p>

**El control.** La bandeja antes del escáner y al recogerla. DINOv2 no encuentra las llaves ni el mando (parecido 0,00) y el resto da de 0,90 a 0,98.
> «Te faltan las llaves y el mando del coche.»

## Arquitectura

<p align="center"><img src="docs/entrega/arquitectura.jpg" alt="Arquitectura de Unlost" width="900"></p>

Whisper pasa la voz a texto y Qwen2.5 elige la parte. Si ninguna opción llega a 0,7, Unlost pregunta. Cada parte mira con sus modelos, **el código decide con el perfil** y la respuesta sale en voz y en la imagen marcada. Cada petición deja una línea en `registro.jsonl` con lo que oyó, lo que eligió y por qué.

| Pieza | Modelo | Para qué |
|---|---|---|
| Oír | [Whisper small](https://github.com/openai/whisper) | Voz a texto, en español o en inglés |
| Entender | [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) | Puntúa cada opción (carta, control, donde o ninguna) con la probabilidad de su palabra, con ejemplos en la pregunta (*few-shot*) |
| Leer la carta | [Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct) | Copia cada plato de la foto en JSON, con su caja, su precio y sus alérgenos |
| Dibujar el plato | [Stable Diffusion 3.5 Medium](https://huggingface.co/stabilityai/stable-diffusion-3.5-medium) | Una imagen orientativa del plato verde que elige el viajero. Nunca cambia un color |
| Situar la foto | [GeoCLIP](https://github.com/VicenteVivan/geo-clip) + [Nominatim](https://nominatim.org/) | Los 3 puntos más probables y el nombre de la ciudad y el barrio |
| Encontrar objetos | [OWLv2](https://huggingface.co/google/owlv2-base-patch16-ensemble) | Busca los objetos de la bandeja por su nombre |
| Nombrarlos | [CLIP ViT-B/32](https://huggingface.co/openai/clip-vit-base-patch32) | Elige el nombre de cada objeto |
| Compararlos | [DINOv2 small](https://huggingface.co/facebook/dinov2-small) | Cuánto se parece cada objeto antes y después del escáner |
| Hablar | [gTTS](https://github.com/pndurette/gTTS) | La respuesta en el idioma del perfil |

Todo corre en una **T4 gratis de Colab**. El tipo de cambio viene de [Frankfurter](https://frankfurter.dev/), con una tabla fija de reserva por si no hay internet.

## Decisiones técnicas

Las que más pesan. Todas, con lo que probamos y lo que salió mal, en [`docs/decisiones.md`](docs/decisiones.md).

- **El modelo interpreta, el código decide.** El color de cada plato lo ponen reglas en Python con el [Reglamento (UE) 1169/2011](https://eur-lex.europa.eu/eli/reg/2011/1169/oj) y el perfil, primero la salud y después el precio. La salud no puede depender de lo que un modelo crea saber.
- **Ante la duda, gris.** Si la carta no lo aclara, el plato sale gris con la pregunta para el camarero. El único fallo medido de la carta va siempre hacia el gris, nunca hacia un verde que no toca.
- **Un modelo de visión y lenguaje en vez de OCR + LLM.** Lo medimos con cinco lectores y la misma carta. Con EasyOCR y Qwen2.5 de 1,5B o 3B salen como mucho 5 de 7 colores bien, y los dos dejan verdes falsos. El de 7B ni devuelve un JSON válido. Qwen3-VL-4B ve la página entera: 6 de 7 y ningún verde falso.
- **La duda de GeoCLIP sale de la distancia, no de su probabilidad.** Su probabilidad es siempre bajísima (de 0,006 a 0,038), así que Unlost duda cuando sus 3 puntos se separan más de 25 km.
- **Tres modelos pequeños mejor que uno grande en el control.** El YOLO de clase no conoce llaves ni carteras. OWLv2 las encuentra, CLIP las nombra (OWLv2 llamó «headphones» al cinturón) y DINOv2 compara, porque separa mejor que CLIP (0,81 frente a 0,75).
- **Un umbral para preguntar.** Por debajo de 0,7 Unlost pregunta en vez de actuar. Lo subimos de 0,5 tras probarlo con jerga.

## Resultados

Medidos en Colab (T4) con nuestros ejemplos, que están en [`ejemplos/`](ejemplos/) con lo que debería salir en cada uno.

| Parte | Métrica | Resultado |
|---|---|---|
| Oír | WER de Whisper | **0 %** en las 10 frases de los criterios (los 5 audios a ciegas no tienen frase con la que comparar). 6,7 % en la carta, donde solo escribe «El Uno» por «El 1» |
| Entender | Precision por opción | **1,0** en carta, donde y ninguna. El control baja a 0,5 porque las frases de la maleta acaban en control |
| La carta | Precision / recall del verde | **1,0 / 0,6**. Todo lo verde se puede pedir. 2 de 5 verdes salen grises porque Qwen3-VL no lee el «(9)» de los Carciofi |
| ¿Dónde estoy? | Error en km | Panteón **0,6 km**, Callao **0,2 km**, castillo de Alicante **1,0 km**. Cuando da un sitio, acierta 3 de 4 |
| El control | Precision / recall del rojo | **1,0 / 1,0** en los 16 objetos de las dos bandejas |

Los fallos también están medidos y se cuentan en el cuaderno. Brașov cae en Italia, a 1.256 km, sin dudar. Los vídeos dudan: en la mitad con pinos y cielo ningún fotograma cae en Alicante, y en la de la ciudad y el mar solo 3 de 8. Con todo en la bandeja, las llaves y los dos trozos del mando pasan justos (0,53, 0,53 y 0,51), y los umbrales salen de una sola bandeja.

## Cómo lo hicimos

Cada funcionalidad empezó como una **historia con criterios de aceptación** y se planificó con [OpenSpec](https://github.com/Fission-AI/OpenSpec) antes de escribir código. Después, una tarea cada vez, con su test y su commit, y cada parte probada en Colab con fotos, vídeos y audios de verdad antes de unirla a `main`.

<p align="center"><img src="docs/entrega/openspec.jpg" alt="El flujo con OpenSpec" width="820"></p>

- **21 cambios de OpenSpec** archivados, con su propuesta, su diseño y sus tareas, en [`openspec/changes/archive/`](openspec/changes/archive/). Lo que Unlost hace hoy, en 8 specs en [`openspec/specs/`](openspec/specs/).
- **464 tests** (462 pasan y 2 se saltan sin OpenCV) con pytest que corren en el portátil en segundos, con los modelos sustituidos por dobles. Uno por cada criterio de las historias, y otro que compila cada celda del cuaderno.
- **Más de 20 PRs** unidos a `main` entre los dos, y más de 230 commits.
- **Seis cuadernos de evidencias** ya ejecutados en [`evidencias/`](evidencias/): uno por parte, con todo lo que probamos y también lo que descartamos, y las dos comparaciones de modelos de la carta, la de [lectores](evidencias/comparar_lectura.ipynb) y la de [los modelos que dibujan el plato](evidencias/comparar_plato.ipynb).
- **El cuaderno no se edita a mano.** `scripts/exportar_notebook.py` lo monta a partir del código de `unlost/`, así que lo que se ejecuta en Colab es exactamente lo que pasan los tests.
- **El profesor, en el bucle.** Lo que dijo en cada seguimiento y lo que cambiamos por ello abre el cuaderno de entrega. Por ejemplo, la carta bajó de 1.062 a 745 líneas cuando pidió código más simple.

## Pruébalo

**En Colab (recomendado).** Abre [`entrega/unlost.ipynb`](https://colab.research.google.com/github/ra-and5/unlost/blob/main/entrega/unlost.ipynb), pon la GPU T4 y dale a *Ejecutar todo*. Para que dibuje el plato hace falta el secreto `HF_TOKEN` de Hugging Face con acceso a SD 3.5 Medium. Cuando pida los ejemplos, sube la carpeta de [`ejemplos/`](ejemplos/) que indique. Para probar una sola parte, usa su cuaderno de [`cuadernos/`](cuadernos/).

**Los tests, en local.**

```bash
git clone https://github.com/ra-and5/unlost.git && cd unlost
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest        # 462 passed, 2 skipped
```

## Estructura

```
unlost/            el código, un archivo por pieza (14 archivos, unas 2.300 líneas)
tests/             464 tests, uno o varios por escenario de las specs
entrega/           el cuaderno que se entrega, generado
cuadernos/         un cuaderno por parte, para probarlas por separado
evidencias/        los cuadernos por parte ya ejecutados en Colab
ejemplos/          audios, fotos y vídeos de la demo, y en JSON lo que debería salir
scripts/           el exportador y las piezas de cada parte del cuaderno
openspec/          las specs vivas y el historial de cambios
docs/              la guía desde cero, las decisiones y los diagramas
```

La [guía](docs/guia.md) explica el proyecto desde cero, pieza a pieza, y cómo seguir.

## Límites conocidos

- Leer la carta tarda de 86 s (la preparada) a 440 s (Rione 13, 56 platos) en la T4, casi todo en Qwen3-VL. Para unas gafas haría falta un modelo más pequeño o un servidor.
- Un LLM de 1,5B puede equivocarse muy seguro. «¿Ya sale mi maleta?» sale control con 0,96. Queda en el registro, pero el umbral no lo frena.
- GeoCLIP no sabe dudar de un sitio que se parece a otro (Brașov), y un paisaje sin nada característico no se puede situar.
- Los umbrales del control salen de una sola bandeja.

## Lo que aprendimos y lo que haríamos distinto

- **Las hipótesis se miden.** Con cuatro funcionalidades, el clasificador bajó a 6 de 9 criterios y 1 de 5 a ciegas. Creímos que sumar los tokens castigaba a las opciones largas, puntuamos solo el primero y las seguridades salieron casi iguales (0,604 frente a 0,608). Lo que lo subió a 8 de 9 fue poner ejemplos resueltos en la pregunta.
- **Un modelo más grande no arregla un mal enfoque.** Con OCR, pasar de Qwen 1.5B a 3B y 7B no mejoró la carta: el de 3B se inventa los alérgenos y el de 7B escribe los precios con coma y se queda sin memoria con Rione 13. Cambiar a un modelo que ve la página sí lo arregló.
- **Hay que abrir las fotos, no elegirlas por el título.** Dos pruebas de GeoCLIP no valían. Una era un azulejo con el nombre de la plaza escrito, que CLIP puede leer, y otra una captura de OpenStreetMap. Desde entonces usamos también fotos nuestras que no están en internet.
- **Los tests prueban archivos y Colab ejecuta cuadernos.** Un import en varias líneas pasó todos los tests y rompió el cuaderno al exportarlo. Ahora un test compila cada celda.
- **Colab gratis manda.** Ejecutar el cuaderno entero para probar una parte gastó el cupo de GPU, así que hicimos un cuaderno por parte. SD 3.5 con su codificador T5 agotó tres veces los 12,7 GB de RAM y va sin él.
- **Lo que haríamos distinto.** Medir con más datos desde el principio (más bandejas, más audios a ciegas y más cartas reales), porque varios umbrales salen de pocos ejemplos. Y escribir el código corto desde el primer día en vez de recortarlo después.

## Licencia y créditos

El código está bajo la [licencia MIT](LICENSE). Las fotos, los vídeos y los audios de `ejemplos/` no entran en ella y llevan cada uno su crédito.

- **Nuestros.** La carta preparada, las cuatro cartas reales de Roma (Da Enzo, Mama Eat, Rione 13 y Voglia di Pizza), las bandejas, la foto de Callao, la de Brașov, la foto y el vídeo del castillo de Alicante y los audios.
- **De Wikimedia Commons.** El cartel del metro de Roma es de Wilfredor (CC0 1.0), en [`ejemplos/carta.json`](ejemplos/carta.json). Las fotos de Roma y Lisboa llevan su autor y su licencia en [`ejemplos/donde.json`](ejemplos/donde.json).
- **Mapas** © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright).

## Autores

**Rares Andrei Mocanu** y **Nikolas Moses Kaplan**.
