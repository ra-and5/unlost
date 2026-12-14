# Design

## Contexto

`construir_notebook` junta la parte principal de cada pieza (`principal(raiz)`), el resumen y los anexos (`a_fondo(raiz)`, más E y F de `general.py`). Los cuadernos por partes usan las mismas dos funciones. Tiempos medidos en Colab el 14/12 (paso «hacer»): las fotos de ¿dónde estoy? y el control, de 1 a 8 s; los audios de la base, menos de 1 s; cada carta, de 43 s (el cartel) a 7 min 24 s (Rione 13).

## Decisiones

1. **Una historia por parte, con la misma forma.** Cómo funciona (con sus modelos) → «Cómo llegamos aquí», con capturas de entonces → los ejemplos de ahora, cada uno con una línea de qué nos encontramos → las medidas → límites. Primero lo que probamos y después lo que sí se ejecuta, como se decidió el 14/12 (antes ponía «Cómo llegamos aquí» después de las medidas). Cada pieza la monta en `entrega(raiz)` reutilizando las celdas de `principal` y `a_fondo`, así que nada se escribe dos veces. Los cuadernos por partes siguen igual.
2. **Todos los ejemplos menos los repetidos.**
   - La base: los cinco de la principal con tarjeta. Los otros diez (cinco criterios y cinco a ciegas) pasan por `medir_base()`, que no enseña tarjetas y saca una tabla con lo oído, lo esperado, lo elegido y la seguridad de cada uno. Así se ven los 15 sin 15 tarjetas.
   - La carta: la preparada con Lucía y con Tom y sus platos, Da Enzo, Voglia di Pizza, Mama Eat y Rione 13 con Tom, y el cartel del metro. Sale Rione 13 con Lucía, que repite carta.
   - ¿Dónde estoy?: el Panteón, Trevi, Vicolo del Cedro, Alfama (Tom), Callao, Brașov y el castillo en foto y en las dos mitades del vídeo.
   - El control: las dos parejas.
3. **Medidas por parte** (el control sabe qué falta por el campo `faltan` de `ejemplos/control.json`), con funciones nuevas en `comun.py` que leen lo que guardó `ver_ejemplo` en `RESULTADOS`, como ya hacen las de la base: `ver_colores()` (la carta), `ver_distancias()` (¿dónde estoy?) y `ver_bandejas()` (el control).
4. **Cómo funciona cada modelo.** Un párrafo por modelo (Whisper, Qwen2.5-1.5B, Qwen3-VL, SD 3.5, GeoCLIP, OWLv2, CLIP y DINOv2): qué entra, qué sale y por qué lo usamos, con la unidad que lo explica (U6 la voz, U7 la realidad aumentada).
5. **Las comparaciones sin ejecutarlas.** Sus resultados ya medidos en tablas, y la cuadrícula de platos (`docs/cuadricula.png`) como imagen.
6. **Código plegado.** Cada celda de código empieza con `#@title <archivo>` y lleva `cellView: form` en su metadata. Colab enseña solo el título, y el código se abre con un clic.
7. **Enlaces de Colab.** Cada celda de destino lleva `metadata.id`, y los enlaces son `[texto](#scrollTo=<id>)`. Las anclas `<a id>` salen (el supuesto 1 de `cuadernos-por-partes` no se cumplió en Colab el 12/12).
8. **Las pruebas en `evidencias/`.** Copias de los cuadernos por partes ejecutados en Colab, que el exportador no genera ni toca. Son un extra, y «Para profundizar» las enlaza.

9. **El diagrama, como imagen.** Colab no dibuja mermaid, así que se hace en HTML (`docs/diagrama.html`), se pasa a PNG con Chrome sin ventana y va dentro de la portada como adjunto del markdown, para que se vea sin subir nada. Lo mismo la cuadrícula de platos y tres capturas de la carta (07/12 y 09/12). El exportador solo usa la biblioteca estándar, así que van ya reducidas en `docs/entrega/` y se adjuntan tal cual.
10. **Cada celda se defiende sola.** Encima de cada celda, una o dos frases: qué se ve y qué decidimos. Nada que no ayude a contarla.

## Supuestos

1. El cuaderno de entrega tarda unos 30 minutos en la T4, instalación incluida: la carta unos 20 y el resto menos de 10. Se mide en Colab.
2. Colab sigue `#scrollTo=<id>` dentro del mismo cuaderno.
3. GitHub enseña las salidas de un `.ipynb` ejecutado, imágenes y audio incluidos.

## Riesgos

- El cupo de GPU de Colab: la ejecución definitiva se hace una sola vez, desde `main`.
- Si el repo no es público al entregar, los enlaces de «Para profundizar» no se abren. → El cuaderno se entiende solo, sin abrirlos.
