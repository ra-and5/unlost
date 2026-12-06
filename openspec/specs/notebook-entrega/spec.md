# notebook-entrega Specification

## Purpose

Genera el único notebook que se entrega a partir del código y los ejemplos del repositorio, para que el notebook y el repo digan siempre lo mismo.

## Requirements

### Requirement: Generar el notebook desde el repo
El sistema SHALL incluir un script que, sin dependencias fuera de la biblioteca estándar de Python, genere un `.ipynb` válido con una sección por cada archivo de `unlost/`: un título en markdown y debajo su código, en el orden en que se usan. Al final MUST añadir las celdas de la demo. El notebook generado MUST NOT editarse a mano.

#### Scenario: Notebook generado
- **WHEN** se ejecuta el script de exportación
- **THEN** se escribe un `.ipynb` que se puede abrir como JSON, con una celda de título y una de código por cada archivo de `unlost/`, y las celdas de la demo al final

#### Scenario: Código idéntico al del repo
- **WHEN** se compara cada celda de código del notebook con su archivo de `unlost/`
- **THEN** el contenido es el mismo

### Requirement: Demo con el registro a la vista
Las celdas de la demo SHALL ejecutar cada ejemplo guardado en el repositorio con su perfil y, si el ejemplo la tiene, con su imagen o su vídeo, y enseñar, debajo de la salida de cada uno, la línea del registro que dejó. Las salidas de cada ejemplo MUST quedar en `salidas/`.

#### Scenario: Ejemplo de la demo
- **WHEN** se ejecuta en Colab la celda de un ejemplo
- **THEN** se ve lo que oyó Unlost, lo que eligió, se escucha la respuesta, que queda en `salidas/`, y debajo aparece su línea de registro.jsonl

### Requirement: Prueba a ciegas
Después de la demo, el notebook SHALL tener una sección «Prueba a ciegas» con una celda por cada audio de `ejemplos/libres.json`. Esos audios MUST NOT tener su frase escrita en el repositorio, para que lo que dicen solo lo sepa Whisper.

#### Scenario: Audio libre
- **WHEN** se ejecuta en Colab la celda de un audio libre
- **THEN** se ve lo que oyó Unlost, lo que eligió junto a la elección esperada, se escucha la respuesta y debajo aparece su línea de registro.jsonl

### Requirement: Pedir los audios si faltan
Antes del primer ejemplo de la demo, si en el entorno no existe la carpeta `ejemplos/`, el notebook SHALL pedir que se suban los audios y MUST guardarlos en `ejemplos/`. Si la carpeta ya existe, MUST NOT pedir nada.

#### Scenario: Colab sin la carpeta de ejemplos
- **WHEN** se ejecuta el notebook en un Colab donde no está `ejemplos/`
- **THEN** pide subir los audios, los guarda en `ejemplos/` y la demo los encuentra

#### Scenario: Colab con la carpeta de ejemplos
- **WHEN** `ejemplos/` ya existe
- **THEN** la demo empieza sin pedir ningún archivo
