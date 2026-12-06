## MODIFIED Requirements

### Requirement: Demo con el registro a la vista
Las celdas de la demo SHALL ejecutar cada ejemplo guardado en el repositorio con su perfil y, si el ejemplo la tiene, con su imagen o su vídeo, y enseñar, debajo de la salida de cada uno, la línea del registro que dejó. Las salidas de cada ejemplo MUST quedar en `salidas/`.

#### Scenario: Ejemplo de la demo
- **WHEN** se ejecuta en Colab la celda de un ejemplo
- **THEN** se ve lo que oyó Unlost, lo que eligió, se escucha la respuesta, que queda en `salidas/`, y debajo aparece su línea de registro.jsonl
