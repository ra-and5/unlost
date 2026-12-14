# notebook-entrega Specification

## Purpose

Genera el único notebook que se entrega a partir del código y los ejemplos del repositorio, para que el notebook y el repo digan siempre lo mismo.

## Requirements

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere el `.ipynb` que se entrega con una sección por cada archivo de `unlost/`: un título en markdown y debajo su código, en el orden en que se usan. Después MUST añadir la versión de entrega de cada pieza, un resumen y «Para profundizar». El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de título y una de código por cada archivo de `unlost/`, y después las cuatro partes, el resumen y «Para profundizar»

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
El cuaderno de entrega SHALL empezar con una portada que tenga un índice enlazado a cada parte y a «Para profundizar». Cada enlace MUST ser `#scrollTo=<id>`, y la celda de destino MUST tener ese `id` en su metadata. El cuaderno de entrega MUST NOT llevar anexos.

#### Scenario: Enlaces de ida y vuelta
- **WHEN** se sigue un enlace del índice o de una parte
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
En el cuaderno de entrega, la base SHALL enseñar con tarjeta sus cinco ejemplos principales y pasar los otros diez (criterios y a ciegas) por `medir_base()`, sin tarjeta y con una tabla. Después SHALL enseñar el WER, la latencia y la matriz de confusión de los 15, con sus conclusiones.

#### Scenario: Medir sin tarjetas
- **WHEN** se ejecuta `medir_base()` en el cuaderno de entrega
- **THEN** no sale ninguna tarjeta, sale una tabla con los 10 audios que no tienen tarjeta, y después `ver_matriz('1-base')` cuenta los 15

### Requirement: Una historia por parte
Cada parte del cuaderno de entrega SHALL llevar, en este orden, cómo funciona con sus modelos, «Cómo llegamos aquí» (lo que probamos antes, con capturas de entonces cuando ya no se ejecuta), sus ejemplos (cada uno con una línea de lo que nos encontramos), sus medidas y sus límites. El cuaderno de entrega MUST llevar todos los ejemplos del repositorio menos Rione 13 con Lucía, y MUST NOT tener anexos. Las celdas de código MUST ir plegadas con `#@title` y `cellView: form`.

#### Scenario: Una parte de la entrega
- **WHEN** se genera el cuaderno de entrega
- **THEN** cada ejemplo tiene debajo de su título una línea de lo que nos encontramos, y cada parte tiene una celda de medidas

#### Scenario: El orden de una parte
- **WHEN** se lee una parte del cuaderno de entrega
- **THEN** «Cómo llegamos aquí» va antes de los ejemplos, y las medidas y los límites, después

#### Scenario: Lo repetido
- **WHEN** se genera el cuaderno de entrega
- **THEN** Rione 13 sale una sola vez, con Tom

#### Scenario: El código plegado
- **WHEN** se abre el cuaderno de entrega en Colab
- **THEN** cada celda de código del paquete enseña solo su título hasta que se abre

### Requirement: Medidas de cada funcionalidad
Después de sus ejemplos, cada funcionalidad SHALL enseñar sus medidas: la carta, cuántos colores acierta en la carta preparada y, por carta, los platos, los colores y el tiempo (`ver_colores()`); ¿dónde estoy?, el error en km de cada foto y cuántas aciertan, dudan o fallan (`ver_distancias()`); el control, lo esperado y lo que sale en cada objeto (`ver_bandejas()`). Cada función MUST contar solo los ejemplos de su carpeta.

#### Scenario: Medidas de ¿dónde estoy?
- **WHEN** se ejecuta `ver_distancias()` después de las fotos
- **THEN** sale una fila por foto con el sitio, el error en km y si acierta, duda o falla, y el total de cada caso

#### Scenario: Medidas de la carta
- **WHEN** se ejecuta `ver_colores()` después de las cartas
- **THEN** sale el acierto de colores de la carta preparada y una fila por carta con sus platos, sus colores y su tiempo

#### Scenario: Medidas del control
- **WHEN** se ejecuta `ver_bandejas()` después de las dos parejas
- **THEN** sale una fila por objeto con lo esperado y lo que salió

### Requirement: El diagrama del proyecto
La portada del cuaderno de entrega SHALL llevar, antes de nada más, un diagrama que cuente Unlost: quién lo usa, lo que entra (voz y foto o vídeo), cómo elige la funcionalidad y, en cada una, qué modelo mira y qué decide el código, y lo que sale (voz e imagen marcada). La imagen MUST ir dentro del cuaderno, como adjunto del markdown.

#### Scenario: La portada
- **WHEN** se abre el cuaderno de entrega sin ejecutarlo
- **THEN** la primera celda enseña el diagrama sin depender de ningún archivo de fuera

### Requirement: Para profundizar
Al final del cuaderno de entrega, «Para profundizar» SHALL enlazar cada cuaderno de `evidencias/` en GitHub y en Colab, y contar la T4 (memoria y tiempos) y cómo trabajamos (la historia, OpenSpec, los tests y el registro). `evidencias/` SHALL tener los cuatro cuadernos por partes ejecutados en Colab, que el exportador MUST NOT sobrescribir.

#### Scenario: Enlace a una prueba
- **WHEN** se genera el cuaderno de entrega
- **THEN** «Para profundizar» enlaza `evidencias/1-base.ipynb`, `2-carta`, `3-donde` y `4-control`

#### Scenario: Exportar no toca las pruebas
- **WHEN** se ejecuta el script de exportación
- **THEN** los archivos de `evidencias/` no cambian
