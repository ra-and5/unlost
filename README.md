# Unlost

*Never lost in translation.*

**Un asistente de viaje para gafas de realidad aumentada que mira lo que tienes delante, escucha lo que le pides y te responde con la imagen marcada y por voz, adaptándose a tu perfil.**

Práctica del bloque 3 de Interacción Persona-Máquina (Grado en Ingeniería en Inteligencia Artificial, Universidad de Alicante, curso 2026-2027).

## Por qué lo hicimos

Cuando viajas a un país cuyo idioma no conoces, lo difícil no es traducir. Lo difícil es saber, por ejemplo, si puedes comer ese plato con tu alergia. Las herramientas que ya existen traducen o reconocen objetos, pero no saben quién eres. Unlost conoce tu perfil y responde pensando en ti.

## Qué hace

| Funcionalidad | Qué le preguntas | Qué te responde |
|---|---|---|
| **La carta sin sustos** | "¿Qué puedo pedir?", mirando una carta en cualquier idioma | Cada plato recuadrado en verde, amarillo o rojo según tus alergias, tu dieta y tu presupuesto, en gris con la pregunta para el camarero si la carta no lo aclara, y el precio en tu moneda. Por voz, hasta 3 platos que puedes comer, primero los típicos. Si le dices el número de uno, te lo dibuja como imagen orientativa |
| **El control de seguridad** | "¿Está todo en la bandeja?", al dejarla en el escáner y al recogerla | Cada objeto de la bandeja en verde si sigue ahí y en rojo si falta, y un aviso por voz de lo que te dejas |
| **¿Dónde estoy?** | "¿Dónde estoy?", con una foto o un vídeo corto de lo que tienes delante | La ciudad y el barrio por voz, sacados solo de la foto con GeoCLIP y sin GPS, y un mapa con los 3 puntos más probables. Si esos puntos caen lejos unos de otros, te dice que no está seguro y te pide una foto de algo reconocible |

## Cómo trabajamos

Cada funcionalidad se escribe primero como una historia con criterios de aceptación y se planifica con [OpenSpec](https://github.com/Fission-AI/OpenSpec) antes de escribir código. Después se construye una tarea cada vez, con su test y su commit, para que el historial cuente qué se hizo y por qué.

| Carpeta | Qué contiene |
|---|---|
| `openspec/config.yaml` | El contexto del proyecto y las reglas que sigue cada plan |
| `openspec/specs/` | Lo que Unlost ya hace, una carpeta por capacidad |
| `openspec/changes/` | Lo que se está construyendo, un cambio por carpeta |
| `unlost/` y `tests/` | El código, un archivo por pieza, y sus tests |
| `ejemplos/` | Los audios, las fotos y el vídeo de la demo, en una carpeta por cuaderno, y en los JSON lo que debería salir en cada uno |
| `docs/` | La guía, explicada desde cero, las decisiones (una fila por cada una) y el diagrama del proyecto |
| `salidas/` | La respuesta hablada de cada petición, con el nombre de su audio. Se genera al ejecutar y no se sube |
| `scripts/exportar_notebook.py` y `scripts/partes/` | Juntan el código en el notebook que se entrega, `entrega/unlost.ipynb` (una historia por parte: cómo funciona, cómo llegamos, ejemplos, medidas y límites), y en un cuaderno por parte en `cuadernos/` para probar cada una por separado |

Qué hay hecho, por qué y cómo seguir, explicado desde cero, en la [guía](docs/guia.md). Cada decisión, con lo que aprendimos y las pruebas que salieron mal, en [decisiones](docs/decisiones.md).

## Estado

Todo está probado en Colab (T4), cada parte con su cuaderno de `cuadernos/`. Los números y lo que salió mal, en [decisiones](docs/decisiones.md).

| Pieza | Estado |
|---|---|
| La base (perfil, entender qué pides, voz y registro) | ✅ El clasificador elige entre la carta, el control, ¿dónde estoy? o ninguna. WER del 0 % en los audios de los criterios, así que los fallos están en entender y no en oír. «Mira mi maleta» sale control, como límite |
| La carta sin sustos | ✅ Qwen3-VL-4B lee la foto entera y el código decide los colores con los números del reglamento. 6 de 7 en la carta preparada (los Carciofi alla giudia salen grises porque no leyó su número). SD 3.5 Medium dibuja el plato que eliges |
| ¿Dónde estoy? | ✅ Acierta la zona en cinco fotos, de 0,2 a 2,2 km, dos de ellas nuestras. Brașov cae en Italia sin dudar, y los vídeos dudan, como límites |
| El control de seguridad | ✅ Con una bandeja nuestra: sin las llaves dice «Te faltan las llaves y el mando del coche» y con todo, «Lo tienes todo». Los umbrales salen de una sola bandeja, como límite |
| El cuaderno de entrega | ✅ Con la forma del cuaderno de la asignatura y métricas de clase en cada parte. Falta ejecutarlo entero en Colab para la entrega del 16/12 |

## Autores

Rares Andrei Mocanu y Nikolas Moses Kaplan.
