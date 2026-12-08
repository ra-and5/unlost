## ADDED Requirements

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
