## ADDED Requirements

### Requirement: Cuaderno de la carta con otro alfabeto
El script SHALL generar también `cuadernos/carta-otro-alfabeto.ipynb`, un cuaderno aparte para probar la carta con una carta en chino. MUST llevar todo el código de `unlost/`, instalar lo mismo que el cuaderno de la carta y pedir solo sus ejemplos. MUST enseñar a Lucía y a Tom con la carta preparada en chino y con la carta real de Deshixuan, cada uno con sus colores frente a los esperados, «El 1» y «The second one» después de la carta preparada, y una celda de métricas con la matriz de colores y la precision y el recall del verde. Este cuaderno MUST NOT entrar en el cuaderno de entrega ni editarse a mano.

#### Scenario: El cuaderno aparte
- **WHEN** se genera `cuadernos/carta-otro-alfabeto.ipynb`
- **THEN** pide solo la carta preparada en chino, la de Deshixuan y los cuatro audios que usa, y tiene las ocho llamadas (dos perfiles por carta, dos platos) y la celda de métricas

#### Scenario: La entrega no cambia
- **WHEN** se genera el cuaderno de entrega
- **THEN** no lleva nada de la carta en chino hasta que se añada a mano en el código, después de probarlo en Colab
