## ADDED Requirements

### Requirement: Frases claras de la carta leídas por el código
El sistema SHALL leer con una tabla fija, en italiano, español, inglés, francés, alemán y portugués, las frases de la carta que dicen si un plato lleva gluten o frutos secos o si es vegetariano. Lo que diga la tabla MUST decidir antes que el LLM, y el LLM MUST preguntarse solo por lo que la tabla deja sin aclarar.

#### Scenario: 1. Frase de apto
- **GIVEN** que soy Lucía y un plato dice «pasta senza glutine · vegetariano»
- **WHEN** Unlost lee la carta
- **THEN** la carta dice que no lleva gluten y que es vegetariano, con esas frases como cita, sin preguntar al LLM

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

### Requirement: La cita del LLM nombra la restricción
Cuando el LLM completa lo que la tabla no aclara, su cita MUST estar tal cual en la carta y MUST nombrar la restricción con una palabra de la tabla. Si no, MUST contar como «no dice».

#### Scenario: 5. Cita que no habla de la restricción
- **GIVEN** que el LLM dice que las tagliatelle llevan gluten y cita «vegetariano»
- **WHEN** Unlost lo comprueba
- **THEN** el gluten sigue como «no dice» y el plato sale ⚪ gris

### Requirement: La carta preparada da los colores esperados
Con `carta_preparada.png` leída por el OCR, el sistema MUST dar a Lucía 🟢 en 1 y 2, 🟡 en 5, 🔴 en 4, 6 y 7 y ⚪ en 3, y a Tom 🟢 del 1 al 4, 🟡 en 5 y 6 y 🔴 en 7, aunque el LLM no aporte nada.

#### Scenario: 6. Colores de la carta preparada
- **GIVEN** las líneas que leyó EasyOCR de `carta_preparada.png` y un LLM que no responde
- **WHEN** Lucía y Tom preguntan qué pueden pedir
- **THEN** a cada uno le salen sus colores esperados
