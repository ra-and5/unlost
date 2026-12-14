# Proposal

## Why

El cuaderno de entrega es lo único que corrige el profesor. Tiene que contar todo lo que hicimos: qué hace Unlost, cómo funciona cada modelo, qué probamos, qué nos encontramos, cómo lo medimos y qué decidimos, con lo de la asignatura aplicado. Ahora lo importante está repartido entre la parte principal y seis anexos, se lee como un muro de código, sus enlaces no saltan en Colab y repite ejemplos que tardan minutos (Rione 13 sale dos veces, 7 min 24 s cada una).

## What Changes

- **Un diagrama al principio** que cuenta el proyecto de un vistazo: quién lo usa, qué pide, qué modelos actúan y qué decide el código en cada funcionalidad.
- Cada celda con el texto justo para situarse y defenderla, sin relleno.
- Una sola historia por parte, sin anexos: cómo funciona (con sus modelos), todos los ejemplos que no se repiten, cada uno con una línea de qué nos encontramos, las medidas, «Cómo llegamos aquí» y los límites.
- **Medidas en cada parte**, no solo en la base:
  - la base, WER, latencia y matriz de confusión de los 15 audios, con una tabla de todos;
  - la carta, el acierto de colores en la carta preparada y una tabla por carta (platos, colores y tiempo);
  - ¿dónde estoy?, el error en km de cada foto y cuántas aciertan, dudan o fallan;
  - el control, lo esperado frente a lo que sale en cada objeto.
- **Cómo funciona cada modelo** en pocas frases, con la unidad de la asignatura que lo explica.
- Las comparaciones de modelos (Qwen 1.5B, 3B y 7B; SD-Turbo, SDXL-Turbo y SD 3.5) entran con sus resultados ya medidos y la cuadrícula de platos, sin volver a ejecutarlas.
- Fuera solo lo repetido: Rione 13 con Lucía (se queda con Tom).
- Código plegado con el formulario de Colab, enlaces `#scrollTo=<id>` y textos con frases cortas y naturales.
- Al final, «Para profundizar»: la T4 y sus tiempos, cómo trabajamos (historias, OpenSpec, tests y registro) y el enlace al repo y a los cuadernos por partes ejecutados en `evidencias/`, que son un extra.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: el cuaderno de entrega lo cuenta todo en una historia por parte, con medidas en cada una y sin anexos.

## Fuera de alcance

- Cambiar lo que hace Unlost. Ningún `.py` de `unlost/` cambia.
- Hacer público el repo, que lo hacemos a mano en GitHub antes de entregar.
- `docs/guia.md`, el README y el seguimiento, que van después.

## Impact

`scripts/exportar_notebook.py`, `scripts/partes/`, sus tests, `entrega/unlost.ipynb`, `cuadernos/` y la carpeta nueva `evidencias/`.
