## ADDED Requirements

### Requirement: La carta pulida
La parte principal del cuaderno de la carta SHALL llevar la carta preparada con Lucía y con Tom, cada una seguida de su plato, una línea que explique por qué a cada uno le sale un color distinto con la misma carta, la carta real de Da Enzo con Lucía y el límite de la pregunta pendiente. El anexo B SHALL empezar con una línea de tiempo de cómo se llegó a Qwen3-VL y llevar las demás cartas reales, Rione 13 incluida.

#### Scenario: La carta real de la principal
- **WHEN** se genera el cuaderno de la carta
- **THEN** la última carta de la parte principal es Da Enzo con Lucía, y Rione 13 sale en el anexo

#### Scenario: Un verde sin precio
- **WHEN** un plato verde de la carta no tiene precio
- **THEN** su rótulo en la foto es solo su número, sin «·»

#### Scenario: Un gris en la foto
- **WHEN** un plato de la carta sale gris
- **THEN** su rótulo en la foto es «?», y la tarjeta del ejemplo enseña la pregunta para el camarero

#### Scenario: El permiso del token
- **WHEN** se abre el cuaderno de la carta
- **THEN** la primera celda de código pide el secreto `HF_TOKEN`, antes de instalar nada

### Requirement: La voz de la carta, corta
La voz de la carta SHALL decir como mucho 3 platos verdes, con su porqué, y MUST contar los demás en lugar de nombrarlos.

#### Scenario: Muchos verdes
- **WHEN** una carta tiene 44 platos verdes
- **THEN** la voz dice 3 y «Hay 41 más en verde en la foto»
