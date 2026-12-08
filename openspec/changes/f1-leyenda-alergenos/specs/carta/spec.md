## ADDED Requirements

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
