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
Cada parte del cuaderno de entrega SHALL empezar con `## <n>. <Qué hace> (<Modelo>)`, sin emojis, con cómo funciona, sus modelos y por qué se eligieron, seguir con sus ejemplos (código plegado con `#@title` y `cellView: form`, y su salida), después «Alternativas evaluadas» con lo que probamos o descartamos y sus cifras en una tabla y el enlace a su cuaderno de `evidencias/`, después sus métricas con lo que dicen y terminar con «Límites». El cuaderno MUST sostenerse solo, sin necesitar los enlaces. El exportador MUST NOT tocar `evidencias/`.

#### Scenario: Una parte de la entrega
- **WHEN** se genera el cuaderno de entrega
- **THEN** cada parte empieza con un título `## <n>. <Qué hace> (<Modelo>)` y termina con una celda de métricas

#### Scenario: Lo repetido
- **WHEN** se genera el cuaderno de entrega
- **THEN** Rione 13 sale una sola vez, con Tom

#### Scenario: El orden de una parte
- **WHEN** se lee una parte del cuaderno de entrega
- **THEN** va el título con su modelo, los ejemplos, «Alternativas evaluadas», las métricas y los límites, en ese orden

#### Scenario: Alternativas evaluadas
- **WHEN** se genera el cuaderno de entrega
- **THEN** cada «Alternativas evaluadas» compara en una tabla, sin adjuntos, y enlaza su cuaderno `evidencias/<n>-<parte>.ipynb`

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

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere el `.ipynb` que se entrega. Después de la portada y la preparación MUST llevar «5. Código fuente», con una celda plegada por archivo de `unlost/` en el orden del pipeline, y después las cuatro partes y las conclusiones. El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de código por cada archivo de `unlost/`, y después las cuatro partes y «10. Conclusiones»

#### Scenario: Código idéntico al del repo
- **WHEN** se compara cada celda de código del notebook con su archivo de `unlost/`, sin su línea `#@title`
- **THEN** el contenido es el mismo

### Requirement: La base en la entrega
En el cuaderno de entrega, la base SHALL enseñar con tarjeta sus cinco ejemplos principales y pasar los otros diez (criterios y a ciegas) por `medir_base()`, sin tarjeta y con una tabla. Después `metricas_base()` SHALL enseñar el WER, la matriz de confusión de los 15 y precision y recall de cada opción.

#### Scenario: Medir sin tarjetas
- **WHEN** se ejecuta `medir_base()` en el cuaderno de entrega
- **THEN** no sale ninguna tarjeta, sale una tabla con los 10 audios que no tienen tarjeta, y después `metricas_base('1-base')` cuenta los 15

## ADDED Requirements

### Requirement: El cuaderno se sostiene solo
El cuaderno de entrega SHALL contar dentro todo lo que se evalúa, sin límite de palabras: la comparación de modelos con sus cifras, las decisiones, las métricas, los límites de cada parte, la generalización y unas conclusiones. Los enlaces al repositorio y a `evidencias/` SHALL ser solo un extra.

#### Scenario: Cada parte completa
- **WHEN** se leen las celdas de markdown del cuaderno de entrega
- **THEN** hay cuatro «Alternativas evaluadas», cuatro «Métricas» y cuatro «Límites», la arquitectura cuenta la generalización y el cuaderno acaba con «10. Conclusiones»

### Requirement: Mapa del cuaderno
Justo después de la portada, el cuaderno de entrega SHALL llevar «Mapa del cuaderno»: una tabla con cada sección, qué hace en una frase, cuántas celdas de código tiene y cuáles, y de qué archivo del repo sale. Cada sección MUST enlazarse con `#scrollTo=<id>`.

#### Scenario: El mapa cuadra con el cuaderno
- **WHEN** se genera el cuaderno de entrega
- **THEN** la segunda celda es el mapa, enlaza las ocho secciones y el número de celdas de código de cada una es el que tiene el cuaderno

## REMOVED Requirements

### Requirement: Para profundizar
**Reason**: El cuaderno de la asignatura no lo tiene y alarga el texto. Cada parte ya enlaza su cuaderno de `evidencias/`.
**Migration**: La T4 y cómo trabajamos quedan en `docs/guia.md` y el README. El escenario de que exportar no toca `evidencias/` pasa a «Una historia por parte».
