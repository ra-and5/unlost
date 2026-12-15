## ADDED Requirements

### Requirement: Comparación de lectores de la carta
El repo SHALL tener un cuaderno que compare cinco formas de leer la carta (EasyOCR con Qwen2.5-1.5B, 3B y 7B en 4 bits, Qwen3-VL-2B y Qwen3-VL-4B) con la carta preparada y Rione 13. Cada lector MUST cargarse, leer las dos cartas y liberarse antes del siguiente, y su respuesta MUST pasar por las mismas reglas que Unlost (`platos_de_la_respuesta` y `pintar`). Con la carta preparada MUST medir, por perfil, los platos leídos, los colores bien, los verdes falsos y los precios bien, y por lector el tiempo de carga, el de lectura y la memoria de GPU.

#### Scenario: 1. Un verde falso
- **GIVEN** que un lector deja en verde la amatriciana para Lucía, que la carta marca con gluten
- **WHEN** se mide ese lector
- **THEN** la tabla le cuenta un verde falso con Lucía

#### Scenario: 2. Un lector que se cuelga
- **GIVEN** que un lector pasa del tiempo máximo leyendo Rione 13
- **WHEN** se ejecuta la comparación
- **THEN** se queda con los platos que llegaron completos, lo apunta como cortado y sigue con el siguiente lector
