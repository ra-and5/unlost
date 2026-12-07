## Purpose

Lee la carta de un restaurante en una foto y dice, plato a plato y según el perfil del viajero, qué puede comer, cuánto le cuesta en su moneda y qué es típico del sitio, sin adivinar lo que la carta no dice.

## ADDED Requirements

### Requirement: Color de cada plato según el perfil
Cuando el viajero pide la carta y hay una foto de una carta, el sistema SHALL marcar cada plato con un color, en este orden de reglas: 🔴 rojo si la carta dice que lleva algo que el viajero no puede comer, ⚪ gris con «?» si la carta no aclara alguno de sus alérgenos o su dieta, 🟢 verde si puede comerlo y el precio no pasa de su presupuesto por plato, y 🟡 amarillo si puede comerlo pero se pasa.

#### Scenario: 1. Verde
- **GIVEN** que soy Lucía (celíaca, vegetariana, 15 € por plato) y miro una carta en italiano
- **WHEN** un plato está marcado en la carta como sin gluten y vegetariano y cuesta 12 €
- **THEN** sale con recuadro 🟢 verde

#### Scenario: 2. Amarillo
- **GIVEN** que soy Lucía y miro la misma carta
- **WHEN** un plato está marcado como sin gluten y vegetariano y cuesta 18 €
- **THEN** sale 🟡 amarillo, porque lo puedo comer pero se pasa de mis 15 €

#### Scenario: 3. Rojo
- **GIVEN** que soy Lucía y miro la misma carta
- **WHEN** la carta dice que un plato lleva gluten, o carne
- **THEN** sale 🔴 rojo, cueste lo que cueste

#### Scenario: 4. Gris, no se sabe
- **GIVEN** que soy Lucía y miro la misma carta
- **WHEN** «Tagliatelle ai funghi» no dice nada sobre el gluten
- **THEN** sale ⚪ gris con «?», y debajo aparece la pregunta para el camarero en el idioma de la carta («Questo piatto contiene glutine?»), sin adivinar si lleva gluten

### Requirement: Los colores salen solo de la carta
Los alérgenos y la dieta de cada plato MUST salir solo de lo que pone la carta, nunca de lo que el modelo de lenguaje sepa del plato.

#### Scenario: 8. Los colores no salen de la memoria del modelo
- **GIVEN** que el modelo de lenguaje cree saber que un plato lleva gluten, pero la carta no lo dice
- **WHEN** Unlost decide su color
- **THEN** el plato sale ⚪ gris, porque solo cuenta lo que pone la carta

### Requirement: Foto marcada
El sistema SHALL guardar la foto de la carta con un recuadro del color de cada plato, y el «?» y la pregunta para el camarero en los grises, en `salidas/` con el nombre del audio de la petición y el de la foto, para que la misma pregunta con varias cartas no se pise.

#### Scenario: Foto marcada en salidas
- **WHEN** Unlost responde a `c11_que_puedo_pedir.wav` con la foto `carta_preparada.png`
- **THEN** queda `salidas/c11_que_puedo_pedir_carta_preparada.jpg` con un recuadro por plato

### Requirement: Precio en la moneda del viajero
El sistema SHALL mostrar el precio de cada plato convertido a la moneda del perfil («12 € ≈ 10,01 £») y MUST decidir entre verde y amarillo con el precio convertido frente al presupuesto por plato del perfil. El cambio MUST pedirse a un servicio web con el cambio del día. Si el servicio no responde, MUST usarse un cambio fijo guardado en el código, con su fecha, y Unlost MUST seguir funcionando.

#### Scenario: 5. Precio en su moneda
- **GIVEN** que soy Tom (libras, 12 £ por plato, unos 14,40 €) y miro una carta con precios en euros
- **WHEN** Unlost pinta los platos
- **THEN** cada precio aparece también en libras («12 € ≈ … £») y el verde o el amarillo se decide con ese precio frente a mis 12 £

#### Scenario: 6. Cambio con reserva
- **GIVEN** que el servicio web del cambio no responde
- **WHEN** Unlost convierte los precios
- **THEN** usa el cambio fijo del código, sigue funcionando y el registro apunta que el cambio salió del código («fijo») y su fecha

### Requirement: Recomendación hablada
El sistema SHALL contestar por voz, en el idioma del perfil, recomendando platos verdes de la carta que son típicos del sitio, con una línea por plato que diga qué es y de dónde viene, y por qué le va bien al viajero. La línea que aporta el modelo de lenguaje MUST decir solo qué es el plato y de dónde viene, nunca sus ingredientes ni sus alérgenos. Por qué le va bien (sin gluten, vegetariano, precio) MUST salir de la carta y del perfil.

#### Scenario: 7. Recomendación hablada
- **GIVEN** que soy Lucía, mi destino es Roma y la carta tiene un cacio e pepe verde
- **WHEN** Unlost contesta
- **THEN** me dice algo como «Te recomiendo el cacio e pepe, pasta típica de Roma: es vegetariano, sin gluten según la carta y cuesta 12 €», y si soy Tom me lo dice en inglés

#### Scenario: 8. La recomendación no habla de ingredientes
- **WHEN** el modelo de lenguaje describe un plato recomendado
- **THEN** la línea solo dice qué es y de dónde viene («un plato típico de pasta romana»), y si nombra un ingrediente («con queso y pimienta»), un alérgeno o la dieta del perfil, se descarta y el plato se recomienda sin ella

### Requirement: Foto que no vale
Si la foto está borrosa o no es una carta, el sistema SHALL decirlo en el idioma del perfil y pedir otra foto, sin pintar ni inventarse ningún plato.

#### Scenario: 9. Foto que no vale
- **GIVEN** que miro un cartel del metro, o una carta tan borrosa que no se lee
- **WHEN** pregunto «¿Qué puedo pedir?»
- **THEN** Unlost dice que no ve una carta y pide otra foto, y el registro apunta el porqué (por ejemplo, «el OCR no leyó ningún precio»)

### Requirement: Registro de cada plato
En la línea del registro de la petición, el sistema SHALL apuntar cada plato con su nombre, su precio, su color y el motivo del color, y de dónde salió el cambio de moneda («web» o «fijo») con su fecha.

#### Scenario: 10. Registro
- **WHEN** Unlost responde a una petición de la carta
- **THEN** cada plato queda en registro.jsonl con su color y el motivo («gris: la carta no dice si lleva gluten»), para poder enseñar en la defensa por qué pintó cada uno
