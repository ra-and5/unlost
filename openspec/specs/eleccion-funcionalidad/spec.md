# eleccion-funcionalidad Specification

## Purpose

Decide, a partir de la frase del viajero y en cualquier forma o idioma en que lo pida, qué funcionalidad de Unlost toca, y reconoce cuándo no es ninguna o cuándo no está seguro en vez de adivinar.

## Requirements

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
- **THEN** Unlost no adivina: dice que no está seguro y pregunta si quiero que mire si ya sale mi maleta o si está todo en mi bandeja

#### Scenario: Duda entre una funcionalidad y ninguna
- **WHEN** las dos opciones más probables son ninguna y una funcionalidad, y ninguna llega al umbral
- **THEN** Unlost pregunta solo por esa funcionalidad y no ofrece una tercera

#### Scenario: Frase que no es para Unlost con seguridad baja
- **WHEN** digo algo que no tiene que ver con Unlost, como «¿Eres del Barça o del Madrid?», y la opción más segura no llega al umbral
- **THEN** Unlost no elige esa opción y pregunta en vez de adivinar

#### Scenario: Respuesta del modelo fuera de las opciones
- **WHEN** el modelo de lenguaje devuelve algo que no es carta, cinta, control, donde ni ninguna
- **THEN** Unlost lo trata como duda y no elige ninguna funcionalidad

### Requirement: Elegir la funcionalidad por lo que pide el viajero
El sistema SHALL elegir una de estas salidas a partir de la frase transcrita: carta, cinta, control, donde, ninguna o duda. Un modelo de lenguaje SHALL dar la seguridad de cada opción salvo duda, y el código MUST tomar la decisión final con un umbral. La elección MUST NOT depender de palabras clave exactas ni de la imagen. La cinta y el control MUST distinguirse por dónde está el viajero en el aeropuerto, en la cinta de equipajes o en el control de seguridad.

#### Scenario: 1. Carta
- **GIVEN** que tengo una carta delante
- **WHEN** digo «¿qué puedo comer aquí?»
- **THEN** Unlost elige carta

#### Scenario: 2. Cinta
- **GIVEN** que estoy en la cinta de equipajes del aeropuerto
- **WHEN** digo «¿ya sale mi maleta?»
- **THEN** Unlost elige cinta

#### Scenario: 3. Control
- **GIVEN** que estoy en el control de seguridad con mis cosas en la bandeja del escáner
- **WHEN** digo «mira la bandeja» o «¿está todo en la bandeja?»
- **THEN** Unlost elige control

#### Scenario: 4. Otro idioma
- **GIVEN** que mi perfil está en inglés y tengo una carta delante
- **WHEN** digo «what can I eat here?»
- **THEN** Unlost elige carta

#### Scenario: 10. Dónde estoy
- **GIVEN** que estoy en una ciudad que no conozco y tengo delante lo que quiero situar
- **WHEN** digo «¿Dónde estoy?»
- **THEN** Unlost elige donde

#### Scenario: 1. Dónde estoy en inglés (historia 3)
- **GIVEN** que mi perfil está en inglés
- **WHEN** digo «Where am I?»
- **THEN** Unlost elige donde

#### Scenario: El diario del viaje ya no es una funcionalidad
- **WHEN** el modelo de lenguaje puntúa las opciones
- **THEN** album no está entre ellas
