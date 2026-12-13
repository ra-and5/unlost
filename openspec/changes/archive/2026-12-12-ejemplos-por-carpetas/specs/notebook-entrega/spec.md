## MODIFIED Requirements

### Requirement: Pedir los audios si faltan
Los ejemplos SHALL estar en una carpeta por cuaderno dentro de `ejemplos/`, con el mismo nombre que su cuaderno (`1-base`, `2-carta`, `3-donde`, `4-control`), y cada carpeta MUST tener todo lo que usa su cuaderno. Antes del primer ejemplo, el notebook SHALL comprobar que están todos los archivos que usa. Si falta alguno, MUST decir de qué carpeta y cuáles, pedir que se suba esa carpeta entera y guardar cada archivo en ella, carpeta por carpeta. Si están todos, MUST NOT pedir nada.

#### Scenario: Colab sin la carpeta de ejemplos
- **WHEN** se ejecuta `cuadernos/3-donde.ipynb` en un Colab sin ejemplos
- **THEN** pide subir todo lo de `ejemplos/3-donde/`, lo guarda en esa carpeta y los ejemplos lo encuentran

#### Scenario: Cuaderno de entrega
- **WHEN** se ejecuta el cuaderno de entrega en un Colab sin ejemplos
- **THEN** pide las cuatro carpetas, una detrás de otra

#### Scenario: Colab con la carpeta de ejemplos
- **WHEN** están todos los archivos del cuaderno
- **THEN** los ejemplos empiezan sin pedir ningún archivo

#### Scenario: Audio que usan dos cuadernos
- **WHEN** un audio lo usan dos cuadernos
- **THEN** está en las dos carpetas y las dos copias son idénticas
