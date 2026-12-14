## ADDED Requirements

### Requirement: El control pulido
La parte principal del control SHALL llevar las dos parejas de fotos, la de sin las llaves y la de con todo. La foto de antes de cada pareja SHALL borrar la bandeja que quedara de otra ejecución, sin una celda aparte. En la foto de después, la tarjeta SHALL enseñar la foto de antes marcada al lado de la de después y una tabla con cada objeto, su parecido y su color.

#### Scenario: Las dos parejas
- **WHEN** se genera el cuaderno del control
- **THEN** la parte principal tiene cuatro ejemplos, sin ninguna celda `borrar_bandeja`, y el anexo D solo los límites

#### Scenario: La foto de después
- **WHEN** se ejecuta el ejemplo de la foto de después
- **THEN** se ven la foto de antes marcada y la de después en la misma fila, y la tabla objeto → parecido → color
