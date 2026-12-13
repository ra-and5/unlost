## ADDED Requirements

### Requirement: La carta pulida
La parte principal del cuaderno de la carta SHALL llevar la carta preparada con Lucía y con Tom, cada una seguida de su plato, una línea que explique por qué a cada uno le sale un color distinto con la misma carta, la carta real de Da Enzo con Lucía y el límite de la pregunta pendiente. El anexo B SHALL empezar con una línea de tiempo de cómo se llegó a Qwen3-VL y llevar las demás cartas reales, Rione 13 incluida.

#### Scenario: La carta real de la principal
- **WHEN** se genera el cuaderno de la carta
- **THEN** la última carta de la parte principal es Da Enzo con Lucía, y Rione 13 sale en el anexo

#### Scenario: Un verde sin precio
- **WHEN** un plato verde de la carta no tiene precio
- **THEN** su rótulo en la foto es solo su número, sin «·»
