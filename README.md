# Unlost

*Never lost in translation.*

**Un asistente de viaje para gafas de realidad aumentada que mira lo que tienes delante, escucha lo que le pides y te responde con la imagen marcada y por voz, adaptándose a tu perfil.**

Práctica del bloque 3 de Interacción Persona-Máquina (Grado en Ingeniería en Inteligencia Artificial, Universidad de Alicante, curso 2026-2027).

## Por qué lo hicimos

Cuando viajas a un país cuyo idioma no conoces, lo difícil no es traducir. Lo difícil es saber, por ejemplo, si puedes comer ese plato con tu alergia. Las herramientas que ya existen traducen o reconocen objetos, pero no saben quién eres. Unlost conoce tu perfil y responde pensando en ti.

## Qué hace

| Funcionalidad | Qué le preguntas | Qué te responde |
|---|---|---|
| **La carta sin sustos** | "¿Qué puedo pedir?", mirando una carta en cualquier idioma | Cada plato recuadrado en verde, amarillo o rojo según tus alergias, tu dieta y tu presupuesto, en gris con la pregunta para el camarero si la carta no lo aclara, y el precio en tu moneda. Por voz, los platos típicos que puedes comer |
| **El control de seguridad** | "¿Está todo en la bandeja?", al dejarla en el escáner y al recogerla | Cada objeto de la bandeja en verde si sigue ahí y en rojo si falta, y un aviso por voz de lo que te dejas |
| **¿Dónde estoy?** | "¿Dónde estoy?", con una foto de lo que tienes delante | La ciudad y el barrio por voz, sacados solo de la foto con GeoCLIP y sin GPS, y un mapa con los 3 puntos más probables. Si esos puntos caen lejos unos de otros, te dice que no está seguro y te pide una foto de algo reconocible |

## Cómo trabajamos

Cada funcionalidad se escribe primero como una historia con criterios de aceptación y se planifica con [OpenSpec](https://github.com/Fission-AI/OpenSpec) antes de escribir código. Después se construye una tarea cada vez, con su test y su commit, para que el historial cuente qué se hizo y por qué.

| Carpeta | Qué contiene |
|---|---|
| `openspec/config.yaml` | El contexto del proyecto y las reglas que sigue cada plan |
| `openspec/specs/` | Lo que Unlost ya hace, una carpeta por capacidad |
| `openspec/changes/` | Lo que se está construyendo, un cambio por carpeta |
| `unlost/` y `tests/` | El código, un archivo por pieza, y sus tests |
| `ejemplos/` | Los audios, las fotos y el vídeo de la demo, en una carpeta por cuaderno, y en los JSON lo que debería salir en cada uno |
| `docs/` | La guía, explicada desde cero, y las decisiones, una fila por cada una |
| `salidas/` | La respuesta hablada de cada petición, con el nombre de su audio. Se genera al ejecutar y no se sube |
| `scripts/exportar_notebook.py` y `scripts/partes/` | Juntan el código en el notebook que se entrega, `entrega/unlost.ipynb` (parte principal y anexos), y en un cuaderno por parte en `cuadernos/` para probar cada una por separado |

Qué hay hecho, por qué y cómo seguir, explicado desde cero, en la [guía](docs/guia.md). Cada decisión, con lo que aprendimos y las pruebas que salieron mal, en [decisiones](docs/decisiones.md).

## Estado

| Pieza | Estado |
|---|---|
| Reglas del proyecto y flujo de trabajo | ✅ |
| Base (perfil, elegir funcionalidad, voz, registro y notebook de entrega) | ✅ Hecha, con tests y probada en Colab |
| Cambio común (el clasificador elegía entre cuatro; desde el 10/12, `carta`, `control` y `donde`; `atender` recibe la imagen de las gafas y cada respuesta queda en `salidas/`) | ✅ Hecho con tests, probado en Colab y archivado, con 8 de 9 criterios y 3 de 5 a ciegas. «Mira mi maleta» sale cinta en vez de duda y queda como límite conocido |
| La carta sin sustos | ✅ Desde el 09/12 la lee Qwen3-VL-4B mirando la foto entera, y el código decide los colores. Traduce los números de alérgeno con la tabla del reglamento, solo acepta el «no vegetariano» si el ingrediente está escrito en el plato y termina siempre pidiendo que se confirme con el camarero. Hecha con tests y probada en Colab el 09/12 y archivada, con 6 de 7 en la carta preparada (los Carciofi alla giudia salen grises porque no leyó su número) y Rione 13 cortado en 55 platos |
| Cambio del control (`preparar` pasa a ser `control`, 08/12) | ✅ Hecho con tests, probado en Colab el 08/12 y archivado. La frontera con la cinta dejó de hacer falta el 10/12 |
| ¿Dónde estoy? (sustituye al álbum del viaje, 08/12) | ✅ Hecho con tests, probado en Colab el 08/12 y archivado, con seis fotos de ejemplo (dos nuestras que no están en internet). Acierta la zona en cinco, de 0,2 a 2,2 km, y manda Brașov a Italia sin dudar, que queda como límite. Con cuatro opciones la prueba a ciegas baja a 1 de 5 |
| El control de seguridad | ✅ Hecho con tests, probado en Colab el 09/12 y archivado, con tres fotos de una bandeja nuestra. Antes nombra los 7 objetos, sin las llaves dice «Te faltan las llaves y el mando del coche» y con todo «Lo tienes todo». Los umbrales salen de una sola bandeja y quedan como límite |
| Tras la S3 (10/12) | La cinta sale del clasificador (`quitar-cinta`, probado en Colab el 12/12 con 7 de 10 criterios, y la maleta que sale control queda como límite). Cada parte tiene su cuaderno de prueba en `cuadernos/` (`cuadernos`). En marcha: ¿dónde estoy? con vídeo (`donde-video`) y la imagen del plato en la carta (`carta-plato`). El plan está en `docs/guia.md`, sección 8 |

## Autores

Rares Andrei Mocanu y Nikolas Moses Kaplan.
