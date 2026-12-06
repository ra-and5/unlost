# registro-peticiones Specification

## Purpose

Deja traza de cada petición (qué oyó, qué eligió, con cuánta seguridad, con qué modelos y por qué) para poder explicar y comprobar cada decisión de Unlost.

## Requirements

### Requirement: Una línea por petición
Por cada petición que Unlost responde, el sistema SHALL añadir una línea JSON a `registro.jsonl` con: fecha y hora, lo que oyó, el idioma usado, la funcionalidad elegida (carta, timo, maleta, ninguna o duda), la seguridad de cada opción, los modelos usados, el motivo de la decisión y el texto de la respuesta. Las líneas anteriores MUST conservarse.

#### Scenario: 8. Registro de la elección
- **GIVEN** cualquiera de los casos de los criterios 1 a 7 y 9
- **WHEN** Unlost responde
- **THEN** queda una línea en registro.jsonl con lo que oyó, la funcionalidad elegida (o ninguna), con cuánta seguridad y por qué

#### Scenario: Varias peticiones seguidas
- **WHEN** Unlost responde a dos peticiones seguidas
- **THEN** registro.jsonl tiene dos líneas, cada una un JSON válido, en el orden en que llegaron
