## MODIFIED Requirements

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere el `.ipynb` que se entrega con una sección por cada archivo de `unlost/`: un título en markdown y debajo su código, en el orden en que se usan. Después MUST añadir la versión de entrega de cada pieza, un resumen y «Para profundizar». El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de título y una de código por cada archivo de `unlost/`, y después las cuatro partes, el resumen y «Para profundizar»

#### Scenario: Código idéntico al del repo
- **WHEN** se compara cada celda de código del notebook con su archivo de `unlost/`, sin su línea `#@title`
- **THEN** el contenido es el mismo

### Requirement: Parte principal y anexos
El cuaderno de entrega SHALL empezar con una portada que tenga un índice enlazado a cada parte y a «Para profundizar». Cada enlace MUST ser `#scrollTo=<id>`, y la celda de destino MUST tener ese `id` en su metadata. El cuaderno de entrega MUST NOT llevar anexos.

#### Scenario: Enlaces de ida y vuelta
- **WHEN** se sigue un enlace del índice o de una parte
- **THEN** hay una celda del cuaderno con ese `id` en su metadata

### Requirement: Prueba a ciegas
El cuaderno de la base SHALL tener una sección «Prueba a ciegas» con una celda por cada audio de `ejemplos/libres.json`. Esos audios MUST NOT tener su frase escrita en el repositorio, para que lo que dicen solo lo sepa Whisper. En el cuaderno de entrega solo cuentan en la matriz de la base.

#### Scenario: Audio libre
- **WHEN** se ejecuta en Colab la celda de un audio libre
- **THEN** se ve la tarjeta del ejemplo sin WER, porque no hay frase con qué comparar

## ADDED Requirements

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

