# notebook-entrega Specification

## Purpose

Genera el único notebook que se entrega a partir del código y los ejemplos del repositorio, para que el notebook y el repo digan siempre lo mismo.

## Requirements

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere el `.ipynb` que se entrega. Después de la portada y la preparación MUST llevar «5. Código fuente», con una celda plegada por archivo de `unlost/` en el orden del pipeline, y después las cuatro partes y las conclusiones. El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de código por cada archivo de `unlost/`, y después las cuatro partes y «10. Conclusiones»

#### Scenario: Código idéntico al del repo
- **WHEN** se compara cada celda de código del notebook con su archivo de `unlost/`, sin su línea `#@title`
- **THEN** el contenido es el mismo

### Requirement: Demo con el registro a la vista
Las celdas de la demo SHALL ejecutar cada ejemplo del repositorio con su perfil y, si la tiene, con su imagen o su vídeo, y enseñar una tarjeta con lo que oyó, la seguridad de cada opción, lo que eligió con ✓ o ✗, la respuesta y cuánto tardó cada paso. La línea del registro MUST NOT salir entera en cada ejemplo, y `ver_registro()` SHALL enseñarla. Las salidas MUST quedar en `salidas/`.

#### Scenario: Ejemplo de la demo
- **WHEN** se ejecuta en Colab la celda de un ejemplo
- **THEN** se ve lo que oyó Unlost, la seguridad de cada opción, lo que eligió con ✓ o ✗, se escucha la respuesta, que queda en `salidas/`, y cuánto tardó cada paso, sin el JSON del registro

#### Scenario: Ver un registro entero
- **WHEN** se ejecuta `ver_registro()`
- **THEN** se ve entera la última línea de registro.jsonl

### Requirement: Prueba a ciegas
El cuaderno de la base SHALL tener una sección «Prueba a ciegas» con una celda por cada audio de `ejemplos/libres.json`. Esos audios MUST NOT tener su frase escrita en el repositorio, para que lo que dicen solo lo sepa Whisper. En el cuaderno de entrega solo cuentan en la matriz de la base.

#### Scenario: Audio libre
- **WHEN** se ejecuta en Colab la celda de un audio libre
- **THEN** se ve la tarjeta del ejemplo sin WER, porque no hay frase con qué comparar

### Requirement: Pedir los audios si faltan
Los ejemplos SHALL estar en una carpeta por cuaderno dentro de `ejemplos/`, con el mismo nombre que su cuaderno (`1-base`, `2-carta`, `3-donde`, `4-control`), y cada carpeta MUST tener todo lo que usa su cuaderno. Antes del primer ejemplo, el notebook SHALL comprobar que están todos los archivos que usa. Si falta alguno, MUST decir de qué carpeta y cuáles, pedir que se suba esa carpeta entera y guardar cada archivo en ella, carpeta por carpeta. Si están todos, MUST NOT pedir nada.

#### Scenario: Colab sin la carpeta de ejemplos
- **WHEN** se ejecuta `cuadernos/3-donde.ipynb` en un Colab sin ejemplos
- **THEN** pide subir todo lo de `ejemplos/3-donde/`, lo guarda en esa carpeta y los ejemplos lo encuentran

#### Scenario: Cuaderno de entrega
- **WHEN** se ejecuta el cuaderno de entrega en un Colab sin ejemplos
- **THEN** pide las cuatro carpetas, una detrás de otra

#### Scenario: Colab con la carpeta de ejemplos
- **WHEN** están todos los archivos del cuaderno
- **THEN** los ejemplos empiezan sin pedir ningún archivo

#### Scenario: Audio que usan dos cuadernos
- **WHEN** un audio lo usan dos cuadernos
- **THEN** está en las dos carpetas y las dos copias son idénticas

### Requirement: Cuadernos por partes
El script SHALL generar también un cuaderno por cada parte de Unlost (la base, la carta, ¿dónde estoy? y el control) en `cuadernos/`, para probarlas por separado. Cada uno MUST llevar todo el código de `unlost/`, instalar solo lo que usa su parte, pedir solo sus ejemplos y tener la parte principal y la parte a fondo de su pieza. Estos cuadernos MUST NOT entregarse ni editarse a mano.

#### Scenario: Cuaderno de la base
- **WHEN** se genera `cuadernos/1-base.ipynb`
- **THEN** lleva los criterios y la prueba a ciegas, pide solo sus audios, no instala GeoCLIP y no lleva ninguna foto

#### Scenario: Cuaderno de una funcionalidad
- **WHEN** se genera el cuaderno de la carta, de ¿dónde estoy? o del control
- **THEN** lleva solo los ejemplos de esa funcionalidad, con su parte principal y su parte a fondo

### Requirement: Parte principal y anexos
El cuaderno de entrega SHALL empezar con una portada, sin índice, y llevar después la preparación, el código y las cuatro partes. Cada enlace interno MUST ser `#scrollTo=<id>`, y la celda de destino MUST tener ese `id` en su metadata. El cuaderno de entrega MUST NOT llevar anexos.

#### Scenario: Enlaces de ida y vuelta
- **WHEN** se sigue un enlace interno del cuaderno
- **THEN** hay una celda del cuaderno con ese `id` en su metadata

### Requirement: Medidas de la base
El cuaderno de la base SHALL explicar en su parte principal qué paso de un asistente de voz de la Unidad 6 hace cada pieza de Unlost, y terminar su anexo con las medidas de sus audios: el WER de cada criterio y el total, la latencia de cada paso (la primera petición aparte, porque carga los modelos, y la mediana del resto) y una matriz de confusión entre lo esperado y lo elegido. Las medidas MUST contar solo los ejemplos de la carpeta de la base, aunque el notebook tenga otros.

#### Scenario: WER de los criterios
- **WHEN** se ejecuta `ver_wer('1-base')` después de los ejemplos
- **THEN** sale una tabla con lo que se dijo, lo que oyó Whisper y su WER, sin contar mayúsculas, tildes ni signos, y el WER total

#### Scenario: Matriz de confusión
- **WHEN** se ejecuta `ver_matriz('1-base')`
- **THEN** sale una tabla con lo esperado en las filas y lo elegido en las columnas (con duda), y cuántos caen en la diagonal

#### Scenario: Solo la base
- **WHEN** el notebook ya ha ejecutado ejemplos de otras partes
- **THEN** las medidas de la base no los cuentan

### Requirement: La carta pulida
La parte principal del cuaderno de la carta SHALL llevar la carta preparada con Lucía y con Tom, cada una seguida de su plato, una línea que explique por qué a cada uno le sale un color distinto con la misma carta, la carta real de Da Enzo con Lucía y el límite de la pregunta pendiente. El anexo B SHALL empezar con una línea de tiempo de cómo se llegó a Qwen3-VL y llevar las demás cartas reales, Rione 13 incluida.

#### Scenario: La carta real de la principal
- **WHEN** se genera el cuaderno de la carta
- **THEN** la última carta de la parte principal es Da Enzo con Lucía, y Rione 13 sale en el anexo

#### Scenario: Un verde sin precio
- **WHEN** un plato verde de la carta no tiene precio
- **THEN** su rótulo en la foto es solo su número, sin «·»

#### Scenario: Un gris en la foto
- **WHEN** un plato de la carta sale gris
- **THEN** su rótulo en la foto es «?», y la tarjeta del ejemplo enseña la pregunta para el camarero

#### Scenario: El permiso del token
- **WHEN** se abre el cuaderno de la carta
- **THEN** la primera celda de código pide el secreto `HF_TOKEN`, antes de instalar nada

### Requirement: La voz de la carta, corta
La voz de la carta SHALL decir como mucho 3 platos verdes, con su porqué, y MUST contar los demás en lugar de nombrarlos.

#### Scenario: Muchos verdes
- **WHEN** una carta tiene 44 platos verdes
- **THEN** la voz dice 3 y «Hay 41 más en verde en la foto»

### Requirement: ¿Dónde estoy? pulido
La parte principal de ¿Dónde estoy? SHALL empezar por el Panteón, seguir con las fotos nuestras de Callao y Brașov y terminar con el castillo de San Fernando en foto y en vídeo. La regla del vídeo SHALL ir en el anexo C, y la intro MUST enlazarla en lugar de explicarla.

#### Scenario: El primer ejemplo
- **WHEN** se genera el cuaderno de ¿Dónde estoy?
- **THEN** el primer ejemplo de la parte principal es el Panteón, y la regla del vídeo solo sale en el anexo C

### Requirement: El control pulido
La parte principal del control SHALL llevar las dos parejas de fotos, la de sin las llaves y la de con todo. La foto de antes de cada pareja SHALL borrar la bandeja que quedara de otra ejecución, sin una celda aparte. En la foto de después, la tarjeta SHALL enseñar la foto de antes marcada al lado de la de después y una tabla con cada objeto, su parecido y su color.

#### Scenario: Las dos parejas
- **WHEN** se genera el cuaderno del control
- **THEN** la parte principal tiene cuatro ejemplos, sin ninguna celda `borrar_bandeja`, y el anexo D solo los límites

#### Scenario: La foto de después
- **WHEN** se ejecuta el ejemplo de la foto de después
- **THEN** se ven la foto de antes marcada y la de después en la misma fila, y la tabla objeto → parecido → color

### Requirement: La base en la entrega
En el cuaderno de entrega, la base SHALL enseñar con tarjeta sus cinco ejemplos principales y pasar los otros diez (criterios y a ciegas) por `medir_base()`, sin tarjeta y con una tabla. Después `metricas_base()` SHALL enseñar el WER, la matriz de confusión de los 15 y precision y recall de cada opción.

#### Scenario: Medir sin tarjetas
- **WHEN** se ejecuta `medir_base()` en el cuaderno de entrega
- **THEN** no sale ninguna tarjeta, sale una tabla con los 10 audios que no tienen tarjeta, y después `metricas_base('1-base')` cuenta los 15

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

### Requirement: El diagrama del proyecto
La portada del cuaderno de entrega SHALL llevar el título, 2-3 líneas de qué es Unlost y la entrada y la salida en dos viñetas, y antes de la preparación el «Mapa del cuaderno» y tres bloques: «1. Evolución del proyecto» (lo que dijo el profesor en cada seguimiento y lo que cambió, una viñeta por cambio), «2. Arquitectura» (un diagrama solo con el pipeline y 2-3 líneas) y «3. Metodología» (los cuadernos de `evidencias/` con su enlace, el repo y el flujo con OpenSpec, con un diagrama pequeño). Los diagramas MUST ir dentro del markdown en base64, como en el cuaderno de la asignatura, y MUST NOT ir como adjunto.

#### Scenario: La portada
- **WHEN** se abre el cuaderno de entrega en Colab sin ejecutarlo
- **THEN** los dos diagramas se ven sin depender de ningún archivo de fuera

#### Scenario: Entrada y salida
- **WHEN** se lee la portada
- **THEN** hay una viñeta «Entrada» y una «Salida», y la evolución del proyecto va en una viñeta por cambio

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
