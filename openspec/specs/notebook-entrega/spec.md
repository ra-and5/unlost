# notebook-entrega Specification

## Purpose

Genera el único notebook que se entrega a partir del código y los ejemplos del repositorio, para que el notebook y el repo digan siempre lo mismo.

## Requirements

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere el `.ipynb` que se entrega con una sección por cada archivo de `unlost/`: un título en markdown y debajo su código, en el orden en que se usan. Después MUST añadir la parte principal de cada pieza, un resumen y los anexos. El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de título y una de código por cada archivo de `unlost/`, y después las partes principales, el resumen y los anexos

#### Scenario: Código idéntico al del repo
- **WHEN** se compara cada celda de código del notebook con su archivo de `unlost/`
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
Después de la demo, el notebook SHALL tener una sección «Prueba a ciegas» con una celda por cada audio de `ejemplos/libres.json`. Esos audios MUST NOT tener su frase escrita en el repositorio, para que lo que dicen solo lo sepa Whisper.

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
El cuaderno de entrega SHALL empezar con una portada que tenga un índice enlazado a cada parte y a cada anexo. Cada parte principal MUST enlazar con su anexo, y cada anexo MUST enlazar de vuelta con su parte.

#### Scenario: Enlaces de ida y vuelta
- **WHEN** se sigue un enlace del índice, de una parte a su anexo o de un anexo a su parte
- **THEN** el ancla a la que apunta existe en el cuaderno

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
