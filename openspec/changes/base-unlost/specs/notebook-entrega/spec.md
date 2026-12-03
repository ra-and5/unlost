# Spec Delta

## Purpose

Genera el único notebook que se entrega a partir del código y los ejemplos del repositorio, para que el notebook y el repo digan siempre lo mismo.

## ADDED Requirements

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere un `.ipynb` válido con una sección por cada archivo de `unlost/`: un título en markdown y debajo su código, en el orden en que se usan. Al final MUST añadir las celdas de la demo. El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de título y una de código por cada archivo de `unlost/`, y las celdas de la demo al final

#### Scenario: Código idéntico al del repo
- **WHEN** se compara cada celda de código del notebook con su archivo de `unlost/`
- **THEN** el contenido es el mismo

### Requirement: Demo con el registro a la vista
Las celdas de la demo SHALL ejecutar cada ejemplo guardado en el repositorio con su perfil y enseñar, debajo de la salida de cada uno, la línea del registro que dejó.

#### Scenario: Ejemplo de la demo
- **WHEN** se ejecuta en Colab la celda de un ejemplo
- **THEN** se ve lo que oyó Unlost, lo que eligió, se escucha la respuesta y debajo aparece su línea de registro.jsonl
