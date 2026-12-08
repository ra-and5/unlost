# carta Specification

## Purpose

Lee la carta de un restaurante en una foto y dice, plato a plato y según el perfil del viajero, qué puede comer, cuánto le cuesta en su moneda y qué es típico del sitio, sin adivinar lo que la carta no dice.

## Requirements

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
- **GIVEN** que todo el mundo sabe que las tagliatelle llevan gluten, pero la carta no lo dice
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
El sistema SHALL contestar por voz, en el idioma del perfil, diciendo todos los platos verdes de la carta, primero los típicos de la cocina del país del idioma de la carta, y por qué le va bien al viajero a cada uno. El modelo de lenguaje MUST solo decir qué platos son típicos. Todo lo que se dice, también «típico de Italia», MUST escribirlo el código con lo que pone la carta y el perfil.

#### Scenario: 7. Recomendación hablada
- **GIVEN** que soy Lucía y la carta, en italiano, tiene un cacio e pepe verde
- **WHEN** Unlost contesta
- **THEN** me dice «Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €», y si soy Tom, «a typical Italian dish», aunque mi destino sea Lisboa

#### Scenario: 8. La recomendación no habla de ingredientes
- **WHEN** el modelo de lenguaje responde qué platos son típicos, aunque añada algo como «tonnarellis italianos con queso y pimienta»
- **THEN** la voz solo dice lo que escribe el código, así que nunca nombra un ingrediente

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

### Requirement: Leyenda numerada de alérgenos
Si la foto de la carta trae la leyenda numerada de alérgenos (Reglamento (UE) 1169/2011), el sistema SHALL leer en ella el número de cada alergia del perfil. Un plato con su lista de números MUST contar como que la lleva si el número está y como que no la lleva si no está. Sin leyenda, o sin números en el plato, MUST seguir como «no dice».

#### Scenario: 1. Sin el número, apto
- **GIVEN** que soy Lucía (celíaca) y la carta trae la leyenda «(1) glutine»
- **WHEN** un plato lleva al lado «- 3, 7»
- **THEN** cuenta como que la carta dice que no lleva gluten, con la cita «- 3, 7 · (1) glutine»

#### Scenario: 2. Con el número, no apto
- **GIVEN** que soy Tom (frutos secos) y la carta trae la leyenda «8. Frutta a guscio come mandorle»
- **WHEN** un plato lleva al lado «(1, 7, 8)»
- **THEN** sale 🔴 rojo, porque la carta dice que lleva frutos secos

#### Scenario: 3. Sin leyenda, no dice
- **GIVEN** que la carta no trae leyenda de alérgenos
- **WHEN** un plato lleva al lado «(1, 7)»
- **THEN** el gluten sigue como «no dice» y el plato sale ⚪ gris si nada más lo aclara

#### Scenario: 4. Plato sin números, no dice
- **GIVEN** que la carta trae la leyenda
- **WHEN** un plato no lleva ninguna lista de números
- **THEN** sigue como «no dice», porque el OCR pudo no leerlos

#### Scenario: 5. Lo que lleva gana
- **GIVEN** que el LLM cita «con pistacchi» en un plato y la leyenda dice que el plato no tiene el 8
- **WHEN** Unlost decide lo que dice la carta de los frutos secos
- **THEN** queda «no apto», porque la salud va primero

#### Scenario: 6. Registro
- **WHEN** Unlost lee una carta con leyenda
- **THEN** el registro apunta la entrada de la leyenda de cada alergia, y la cita de cada plato lleva su lista de números junto a esa entrada

### Requirement: Frases claras de la carta leídas por el código
El sistema SHALL leer con una tabla fija, en italiano, español, inglés, francés, alemán y portugués, las frases de la carta que dicen si un plato lleva gluten o frutos secos o si es vegetariano. Lo que dice cada plato MUST leerlo solo el código, con esa tabla, las notas para todos y la leyenda, y lo que no aclaran MUST quedarse en «no dice».

#### Scenario: 1. Frase de apto
- **GIVEN** que soy Lucía y un plato dice «pasta senza glutine · vegetariano»
- **WHEN** Unlost lee la carta
- **THEN** la carta dice que no lleva gluten y que es vegetariano, con esas frases como cita

#### Scenario: 2. Frase de no apto
- **GIVEN** que soy Lucía y un plato dice «senza glutine · carne d'agnello»
- **WHEN** Unlost lee la carta
- **THEN** sale 🔴 rojo, porque la carta dice que lleva carne

#### Scenario: 3. Nota general con excepción
- **GIVEN** que soy Tom y la carta dice al pie «Nessun piatto contiene frutta a guscio, tranne il n. 7»
- **WHEN** Unlost lee los platos del 1 al 6, que no dicen nada de frutos secos
- **THEN** cuentan como sin frutos secos, y el 7 no, porque es la excepción

#### Scenario: 4. Lo que niega no cuenta
- **WHEN** un plato dice «senza carne»
- **THEN** no cuenta como que lleva carne

### Requirement: La carta preparada da los colores esperados
Con `carta_preparada.png` leída por el OCR, el sistema MUST dar a Lucía 🟢 en 1 y 2, 🟡 en 5, 🔴 en 4, 6 y 7 y ⚪ en 3, y a Tom 🟢 del 1 al 4, 🟡 en 5 y 6 y 🔴 en 7, sin el LLM.

#### Scenario: 6. Colores de la carta preparada
- **GIVEN** las líneas que leyó EasyOCR de `carta_preparada.png` y un LLM que no responde
- **WHEN** Lucía y Tom preguntan qué pueden pedir
- **THEN** a cada uno le salen sus colores esperados
