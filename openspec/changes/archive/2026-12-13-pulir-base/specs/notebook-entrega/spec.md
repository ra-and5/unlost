## MODIFIED Requirements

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

## ADDED Requirements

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
