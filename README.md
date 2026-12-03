# Unlost

*Never lost in translation.*

**Un asistente de viaje para gafas de realidad aumentada que mira lo que tienes delante, escucha lo que le pides y te responde con la imagen marcada y por voz, adaptándose a tu perfil.**

Práctica del bloque 3 de Interacción Persona-Máquina (Grado en Ingeniería en Inteligencia Artificial, Universidad de Alicante, curso 2026-2027).

## Por qué lo hicimos

Cuando viajas a un país cuyo idioma no conoces, lo difícil no es traducir. Lo difícil es saber si puedes comer ese plato con tu alergia, si el cambio de moneda que te ofrecen es un timo o si llevas en la maleta todo lo que necesitas. Las herramientas que ya existen traducen o reconocen objetos, pero no saben quién eres. Unlost conoce tu perfil y responde pensando en ti.

## Qué hace

| Funcionalidad | Qué le preguntas | Qué te responde |
|---|---|---|
| **La carta sin sustos** | "¿Qué puedo pedir?", mirando una carta en cualquier idioma | Cada plato recuadrado en verde, amarillo o rojo según tus alergias y tu dieta, con el precio en tu moneda |
| **¿Me están timando?** | "¿Cambio aquí?", mirando una casa de cambio o un precio | Lo que recibes de verdad, la trampa marcada en rojo y un aviso por voz |
| **Haz la maleta** | "¿Me falta algo?", con tus cosas encima de la cama | Lo que ya tienes en verde, lo que no puede ir en cabina en rojo y lo que te falta según el viaje |

## Cómo trabajamos

Cada funcionalidad se escribe primero como una historia con criterios de aceptación y se planifica con [OpenSpec](https://github.com/Fission-AI/OpenSpec) antes de escribir código. Después se construye una tarea cada vez, con su test y su commit, para que el historial cuente qué se hizo y por qué.

| Carpeta | Qué contiene |
|---|---|
| `openspec/config.yaml` | El contexto del proyecto y las reglas que sigue cada plan |
| `openspec/specs/` | Lo que Unlost ya hace, una carpeta por capacidad |
| `openspec/changes/` | Lo que se está construyendo, un cambio por carpeta |
| `unlost/` y `tests/` | El código, un archivo por pieza, y sus tests |
| `scripts/exportar_notebook.py` | Junta el código en el notebook que se entrega, `entrega/unlost.ipynb` |

Qué hay hecho, por qué y cómo seguir, explicado desde cero, en la [guía](docs/guia.md).

## Estado

| Pieza | Estado |
|---|---|
| Reglas del proyecto y flujo de trabajo | ✅ |
| Base (perfil, elegir funcionalidad, voz, registro y notebook de entrega) | ✅ Hecha, con tests y probada en Colab |
| F1 · La carta sin sustos | Pendiente |
| Otras tres funcionalidades | Por elegir (ver `docs/guia.md`, «Dónde estamos») |

## Autores

Rares Andrei Mocanu y Nikolas Moses Kaplan.
