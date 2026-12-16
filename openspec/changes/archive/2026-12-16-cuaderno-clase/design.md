# Design

## Context

`construir_notebook` junta la portada, la historia y el índice de `general.py`, la preparación, el código (un título con el docstring y una celda por archivo de `unlost/`), `entrega(raiz)` de cada pieza, el resumen y «Para profundizar». Las imágenes van como adjuntos (`attachment:`), que Colab pierde al abrir el cuaderno desde GitHub. El cuaderno del profesor (`Practica_HCI.ipynb`) tiene 17 celdas: título y 3-4 líneas, el pipeline en base64, y cada modelo con `## emoji Modelo – qué hace`, una o dos frases y su código con la salida.

Métricas que ya hay en `evidencias/` (Colab, 14/12): la base, WER 0 % en 40 palabras y 8 de 15 en la diagonal; la carta, 6 de 7 colores con Lucía y con Tom (los Carciofi salen grises), y Whisper oye «El Uno» por «El 1».

## Goals / Non-Goals

**Goals:**
- Que se lea como el cuaderno de la asignatura y se vea entero en Colab.
- Una métrica de clase por parte, calculada con los ejemplos que se ejecutan.

**Non-Goals:**
- Tocar `unlost/`, `cuadernos/` o `evidencias/`.

## Decisions

1. **Imágenes en base64 dentro del texto.** `comun.imagen(ruta, alt)` devuelve `![alt](data:image/jpeg;base64,…)` con la biblioteca estándar. Las fotos van ya reducidas en `docs/entrega/` (el exportador no usa Pillow). Se quita `adjuntos` de `celda_markdown`.
2. **Portada en `general.py`.** Título `# Unlost: asistente de viaje multimodal para gafas de realidad aumentada` y el lema en cursiva, 3-4 líneas, el diagrama, «Entrada» y «Salida» en viñetas y la historia en 5 viñetas. Fuera el índice: Colab ya tiene el índice lateral.
3. **El código, como el profesor la instalación.** `## 4. Preparación del entorno` y `## 5. Código fuente` con una línea cada uno, y las 14 celdas plegadas sin markdown por archivo (el docstring ya va dentro del código).
4. **Cada parte con la misma forma.** `entrega(raiz)` devuelve: el título numerado con el modelo entre paréntesis (`## 7. Lectura de la carta (Qwen3-VL)`) y 1-2 frases → los ejemplos, con el título de la celda como única etiqueta y un `### 7.1` con el modelo entre paréntesis si la parte tiene un segundo modelo que actúa (SD 3.5 en la carta) → `### Alternativas evaluadas` con una foto y 2-3 viñetas y el enlace a `evidencias/` → `### Métricas`, una celda de código y una línea que la lee.
5. **Ejemplos.** La carta: la preparada con Lucía y con Tom, cada una con su plato, Da Enzo, Rione 13 con Tom y el cartel (salen Voglia di Pizza y Mama Eat). La base: los cinco con tarjeta y `medir_base()` para los otros diez. ¿Dónde estoy? y el control, los que ya tienen; se recortan al escribirlos si pasan del presupuesto de palabras.
6. **Métricas con una función por parte** en `VER_EJEMPLO`, que lee `RESULTADOS` como las de ahora:
   - `metricas_base()`: WER, la matriz de los 15 y precision/recall por opción.
   - `metricas_carta()`: WER de las frases (cada audio una vez), la matriz de colores de la carta preparada (14 platos) y precision/recall del verde, que es lo que el viajero se come.
   - ¿Dónde estoy?: `ver_distancias()`, el error en km con aciertan/dudan/fallan. Sin matriz, porque no hay clases que comparar.
   - `metricas_control()`: la matriz por objeto (esperado rojo/verde frente a verde/gris/rojo) y precision/recall del rojo.
   ¿Dónde estoy? y el control no llevan WER: sus audios son los mismos que los de la base (mismo archivo), así que repetiría el suyo. Las celdas de la carta pasan la frase dicha para su WER.
7. **La línea que lee cada métrica** se escribe con los números de `evidencias/` o de la ejecución definitiva; si cambian al ejecutar, se corrige la línea y se vuelve a generar.
8. **Contar palabras en un test.** `tests/test_exportar.py` cuenta las palabras del markdown sin las imágenes y comprueba que están entre 600 y 1.400.

## Risks / Trade-offs

- Con menos texto se pierde detalle → está en `evidencias/`, `docs/decisiones.md` y la guía, y cada parte enlaza su evidencia.
- El diagrama en base64 pesa unos 470 KB en el `.ipynb` → el ejecutado ya pesa 25 MB; no importa.
- Las líneas de métricas pueden no cuadrar con la ejecución definitiva → la decisión 7.

## Supuestos

1. Colab enseña una imagen `data:image/jpeg;base64` dentro del markdown, como en el cuaderno del profesor.
2. La base, ¿dónde estoy? y el control no tienen captura de «antes». La base lleva una gráfica de los aciertos del clasificador en cada vuelta (los números de su tabla de «Cómo llegamos aquí»), ¿dónde estoy? el mapa de la primera mitad del vídeo y el control la bandeja sin las llaves, los dos sacados de las salidas de `evidencias/`.
3. Precision y recall en el control se cuentan sobre el rojo (lo que falta), y en la carta sobre el verde.
4. `cuaderno-final` se archiva antes de aplicar este cambio, y su tarea 3.1 (la ejecución definitiva) pasa aquí.
