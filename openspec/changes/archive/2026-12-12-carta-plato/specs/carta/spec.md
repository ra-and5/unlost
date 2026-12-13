## ADDED Requirements

### Requirement: Los platos verdes llevan número
Al contestar a una petición de la carta, el sistema SHALL dar un número a cada plato verde, en el orden en que los dice la voz, y MUST usar el mismo número en la voz y en la foto marcada. Si hay algún verde, la respuesta SHALL preguntar, en el idioma del perfil y justo antes de pedir que lo confirme con el camarero, si quiere ver cómo es alguno, y MUST guardar los verdes con su número, su nombre y su descripción como pregunta pendiente. Si no hay ninguno, no pregunta y no queda ninguna pregunta pendiente.

#### Scenario: 1. Verdes numerados
- **GIVEN** que soy Lucía y miro la carta preparada, con los platos 1 y 2 verdes
- **WHEN** pregunto «¿Qué puedo pedir?»
- **THEN** la voz dice «el 1, Carciofi alla giudia» y «el 2, Tonnarelli cacio e pepe», en la foto sus recuadros llevan «1 ·» y «2 ·» delante del precio, y la voz termina con «Si quieres ver cómo es alguno, dime su número. Confírmalo con el camarero antes de pedir.»

#### Scenario: 5. Sin verdes no pregunta
- **GIVEN** que en la carta no hay ningún plato verde para mí
- **WHEN** Unlost contesta
- **THEN** no pregunta si quiero ver alguno y no queda ninguna pregunta pendiente

### Requirement: Dibujar el plato elegido
Si hay una pregunta pendiente, en lo que oye Whisper hay un número y el clasificador no elige otra funcionalidad, el sistema SHALL dibujar el plato verde con ese número con un modelo de difusión, a partir de su nombre y su descripción de la carta. La imagen MUST llevar escrito «Imagen orientativa» (en inglés, «Illustrative image») y la voz MUST decir que lo que lleva el plato lo dice la carta. La pregunta pendiente se mantiene, para poder ver otro.

#### Scenario: 2. Dibuja el que digo
- **GIVEN** que Unlost acaba de leerme la carta preparada
- **WHEN** digo «El 2»
- **THEN** Unlost dibuja los Tonnarelli cacio e pepe, guarda la imagen en `salidas/` con «Imagen orientativa» y dice «Así suele ser Tonnarelli cacio e pepe. Es una imagen orientativa: lo que lleva lo dice la carta. Si quieres ver otro, dime su número.»

#### Scenario: 3. Un número que no está
- **GIVEN** que la carta de antes tenía 2 verdes
- **WHEN** digo «El 9»
- **THEN** Unlost dice «No hay ningún plato con el número 9. Dime uno del 1 al 2.» y no dibuja nada

#### Scenario: 7. En inglés
- **GIVEN** que soy Tom y Unlost acaba de leerme la carta preparada
- **WHEN** digo «The second one»
- **THEN** Unlost dibuja el plato 2 y dice «This is what Tonnarelli cacio e pepe usually looks like. It's only an illustration: the menu says what's in it. If you want to see another one, tell me its number.»

### Requirement: Sin carta antes no se dibuja
El sistema MUST NOT dibujar ningún plato sin una pregunta pendiente. Una petición que no es un número, o que el clasificador da a otra funcionalidad, SHALL atenderse como siempre y borrar la pregunta pendiente.

#### Scenario: 4. Un número sin carta antes
- **GIVEN** que no hay ninguna pregunta pendiente
- **WHEN** digo «El 2»
- **THEN** Unlost lo atiende como cualquier otra frase y no dibuja nada

#### Scenario: 6. Otra petición
- **GIVEN** que hay una pregunta pendiente
- **WHEN** pregunto «¿Dónde estoy?» con una foto
- **THEN** Unlost contesta con ¿dónde estoy? y la pregunta pendiente se borra

### Requirement: La imagen no decide nada
La imagen del plato MUST NOT cambiar el color de ningún plato ni la recomendación, y la voz al enseñarla MUST NOT nombrar ingredientes ni alérgenos. Todo lo que dice la escribe el código.

#### Scenario: 8. Solo es orientativa
- **WHEN** el modelo dibuja algo que la carta no dice (por ejemplo, marisco en un plato vegetariano)
- **THEN** el plato sigue con su color y la voz solo dice su nombre y que la imagen es orientativa

### Requirement: El modelo de difusión solo mientras se usa
El modelo de difusión SHALL cargarse solo al dibujar un plato, en media precisión y sin el codificador T5, y MUST liberarse de la memoria de la GPU al acabar, también si falla. Si falla, Unlost SHALL decirlo y pedir que se pregunte al camarero cómo es el plato.

#### Scenario: 9. Carga, dibuja y libera
- **WHEN** Unlost dibuja un plato, salga bien o falle
- **THEN** el modelo deja la GPU al acabar, y si ha fallado la voz dice «No he podido dibujar el plato. Pregúntale al camarero cómo es.» y el registro apunta el error

### Requirement: Registro del plato dibujado
En la línea del registro de la petición, el sistema SHALL apuntar un bloque `plato` con el número, el nombre, la frase que se le dio al modelo, el modelo, los segundos de carga y de dibujo, la ruta de la imagen y el error si lo hubo.

#### Scenario: 10. Registro
- **WHEN** Unlost dibuja un plato
- **THEN** registro.jsonl tiene el bloque `plato` con «Tonnarelli cacio e pepe», su frase y cuánto tardó, para enseñar en la defensa qué se le pidió al modelo
