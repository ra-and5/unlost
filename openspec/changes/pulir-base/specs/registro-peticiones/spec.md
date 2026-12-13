## ADDED Requirements

### Requirement: Cuánto tarda cada paso
Cada línea de `registro.jsonl` SHALL guardar los segundos que tardó cada paso de la petición: oír, entender, hacer y hablar.

#### Scenario: Tiempos de una petición
- **WHEN** Unlost responde
- **THEN** la línea guarda los segundos de oír, entender, hacer y hablar, y la primera petición incluye cargar los modelos
