## MODIFIED Requirements

### Requirement: Parte principal y anexos
El cuaderno de entrega SHALL empezar con una portada, sin índice, y llevar después la preparación, el código y las cuatro partes. Cada enlace interno MUST ser `#scrollTo=<id>`, y la celda de destino MUST tener ese `id` en su metadata. El cuaderno de entrega MUST NOT llevar anexos.

#### Scenario: Enlaces de ida y vuelta
- **WHEN** se sigue un enlace interno del cuaderno
- **THEN** hay una celda del cuaderno con ese `id` en su metadata

### Requirement: El diagrama del proyecto
La portada del cuaderno de entrega SHALL llevar el título, 2-3 líneas de qué es Unlost y la entrada y la salida en dos viñetas, y antes de la preparación tres bloques: cómo llegamos aquí (lo que dijo el profesor en cada seguimiento y lo que cambió, una viñeta por cambio), la arquitectura final (un diagrama solo con el pipeline y 2-3 líneas) y cómo está hecho (los cuadernos de `evidencias/` con su enlace, el repo y el flujo con OpenSpec, con un diagrama pequeño). Los diagramas MUST ir dentro del markdown en base64, como en el cuaderno de la asignatura, y MUST NOT ir como adjunto.

#### Scenario: La portada
- **WHEN** se abre el cuaderno de entrega en Colab sin ejecutarlo
- **THEN** los dos diagramas se ven sin depender de ningún archivo de fuera

#### Scenario: Entrada y salida
- **WHEN** se lee la portada
- **THEN** hay una viñeta «Entrada» y una «Salida», y cómo llegamos aquí va en una viñeta por cambio

### Requirement: Una historia por parte
Cada parte del cuaderno de entrega SHALL empezar con `## <n>. <Qué hace> (<Modelo>)`, sin emojis, y 1-2 frases, seguir con sus ejemplos (código plegado con `#@title` y `cellView: form`, y su salida), después «Alternativas evaluadas» con una sola foto en base64, 2-3 viñetas y el enlace a su cuaderno de `evidencias/`, y terminar con sus métricas. El exportador MUST NOT tocar `evidencias/`.

#### Scenario: Una parte de la entrega
- **WHEN** se genera el cuaderno de entrega
- **THEN** cada parte empieza con un título `## <n>. <Qué hace> (<Modelo>)` y termina con una celda de métricas

#### Scenario: Lo repetido
- **WHEN** se genera el cuaderno de entrega
- **THEN** Rione 13 sale una sola vez, con Tom

#### Scenario: El orden de una parte
- **WHEN** se lee una parte del cuaderno de entrega
- **THEN** va el título con su modelo, los ejemplos, «Alternativas evaluadas» y las métricas, en ese orden

#### Scenario: Alternativas evaluadas
- **WHEN** se genera el cuaderno de entrega
- **THEN** cada «Alternativas evaluadas» tiene una imagen `data:image/…;base64`, como mucho 3 viñetas y un enlace a `evidencias/<n>-<parte>.ipynb`

#### Scenario: El código plegado
- **WHEN** se abre el cuaderno de entrega en Colab
- **THEN** cada celda de código enseña solo su título hasta que se abre

#### Scenario: Exportar no toca las pruebas
- **WHEN** se ejecuta el script de exportación
- **THEN** los archivos de `evidencias/` no cambian

### Requirement: Medidas de cada funcionalidad
Cada parte SHALL terminar con una sola celda de métricas de clase, con los ejemplos de su carpeta, y una línea debajo que la lee con los números de la ejecución en Colab. Las métricas son el WER de Whisper, una matriz de confusión y precision y recall. Una métrica que no se puede calcular con los ejemplos que hay, o que repite la de otra parte, MUST NOT salir.

#### Scenario: Medidas de la base en la entrega
- **WHEN** se ejecuta la celda de métricas de la base
- **THEN** sale el WER de las frases conocidas, la matriz de confusión de los 15 audios y precision y recall de cada opción

#### Scenario: Medidas de la carta
- **WHEN** se ejecuta la celda de métricas de la carta
- **THEN** sale el WER de sus frases, la matriz de colores esperados frente a los que salen en la carta preparada y precision y recall del verde

#### Scenario: Medidas del control
- **WHEN** se ejecuta la celda de métricas del control
- **THEN** sale la matriz de cada objeto (lo esperado frente al color que sale) y precision y recall del rojo, lo que falta, sin WER (sus audios son los de la base)

#### Scenario: Medidas de ¿dónde estoy?
- **WHEN** se ejecuta la celda de métricas de ¿dónde estoy?
- **THEN** sale el error en km de cada foto con cuántas aciertan, dudan o fallan, sin WER (sus audios son los de la base) ni matriz de confusión

## ADDED Requirements

### Requirement: Texto corto
El markdown del cuaderno de entrega SHALL sumar entre 600 y 1.200 palabras, sin contar las imágenes ni los títulos de las celdas de código.

#### Scenario: Contar palabras
- **WHEN** se cuentan las palabras de las celdas de markdown del cuaderno de entrega, sin las imágenes en base64
- **THEN** salen entre 600 y 1.200

## REMOVED Requirements

### Requirement: Para profundizar
**Reason**: El cuaderno de la asignatura no lo tiene y alarga el texto. Cada parte ya enlaza su cuaderno de `evidencias/`.
**Migration**: La T4 y cómo trabajamos quedan en `docs/guia.md` y el README. El escenario de que exportar no toca `evidencias/` pasa a «Una historia por parte».
