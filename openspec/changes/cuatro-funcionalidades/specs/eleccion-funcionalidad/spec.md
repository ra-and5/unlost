## REMOVED Requirements

### Requirement: Elegir la funcionalidad por la frase
**Reason**: El timo se cayó el 03/12 y la maleta se divide en cinta y preparar, así que las opciones y sus escenarios cambian.
**Migration**: La sustituye «Elegir entre las cuatro funcionalidades por la frase».

## ADDED Requirements

### Requirement: Elegir entre las cuatro funcionalidades por la frase
El sistema SHALL elegir una de estas salidas a partir de la frase transcrita: carta, cinta, preparar, album, ninguna o duda. Un modelo de lenguaje SHALL dar la seguridad de cada opción (carta, cinta, preparar, album, ninguna) y el código MUST tomar la decisión final con un umbral. La elección MUST NOT depender de palabras clave exactas ni de la imagen. La cinta y preparar MUST distinguirse por lo que quiere hacer el viajero, no por la palabra «maleta».

#### Scenario: 1. Carta
- **GIVEN** que tengo una carta delante
- **WHEN** digo «¿qué puedo comer aquí?»
- **THEN** Unlost elige carta

#### Scenario: 2. Cinta
- **GIVEN** que estoy en la cinta de equipajes del aeropuerto
- **WHEN** digo «¿ya sale mi maleta?»
- **THEN** Unlost elige cinta

#### Scenario: 3. Preparar
- **GIVEN** que tengo todas mis cosas encima de la cama
- **WHEN** digo «preparar la mochila» o «preparar la maleta»
- **THEN** Unlost elige preparar

#### Scenario: 4. Otro idioma
- **GIVEN** que mi perfil está en inglés y tengo una carta delante
- **WHEN** digo «what can I eat here?»
- **THEN** Unlost elige carta

#### Scenario: 10. Álbum
- **GIVEN** que tengo las fotos del viaje
- **WHEN** digo «hazme el diario del viaje»
- **THEN** Unlost elige album

## MODIFIED Requirements

### Requirement: Decir que no sabe hacerlo
Cuando la opción más segura sea ninguna y llegue al umbral, el sistema SHALL no elegir ninguna funcionalidad, decir en el idioma del perfil que eso no lo sabe hacer y recordar las cuatro cosas que sí hace.

#### Scenario: 5. Petición que no es de Unlost
- **GIVEN** que pido algo que Unlost no hace
- **WHEN** digo «¿qué tiempo hace mañana?»
- **THEN** Unlost no elige ninguna funcionalidad, dice que eso no lo sabe hacer y recuerda las cuatro cosas que sí hace

### Requirement: Preguntar cuando duda
Cuando la opción más segura no llegue al umbral, el sistema SHALL no elegir ninguna funcionalidad, decir que no está seguro y preguntar, en el idioma del perfil, entre las dos opciones más probables. Si una de esas dos es ninguna, MUST preguntar solo por la otra funcionalidad, sin ofrecer una tercera.

#### Scenario: 6. Frase ambigua
- **GIVEN** que la frase vale para dos cosas
- **WHEN** digo «mira mi maleta»
- **THEN** Unlost no adivina: dice que no está seguro y pregunta si quiero que mire si ya sale mi maleta o qué me falta en la maleta

#### Scenario: Duda entre una funcionalidad y ninguna
- **WHEN** las dos opciones más probables son ninguna y una funcionalidad, y ninguna llega al umbral
- **THEN** Unlost pregunta solo por esa funcionalidad y no ofrece una tercera

#### Scenario: Frase que no es para Unlost con seguridad baja
- **WHEN** digo algo que no tiene que ver con Unlost, como «¿Eres del Barça o del Madrid?», y la opción más segura no llega al umbral
- **THEN** Unlost no elige esa opción y pregunta en vez de adivinar

#### Scenario: Respuesta del modelo fuera de las opciones
- **WHEN** el modelo de lenguaje devuelve algo que no es carta, cinta, preparar, album ni ninguna
- **THEN** Unlost lo trata como duda y no elige ninguna funcionalidad
