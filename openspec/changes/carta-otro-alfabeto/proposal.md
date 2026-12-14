# Proposal

## Why

La carta solo se ha probado con alfabeto latino y precios en euros. El criterio de la asignatura es que generalice («otros idiomas, otras cartas, otros países»), y no sabemos qué pasa con una carta en chino. Al mirarlo en el código salen tres huecos: Unlost no reconoce el yuan (元, CNY o RMB dejan la moneda vacía y no convierte), toma el ¥ como yen aunque la carta esté en chino (y convertiría con un cambio unas 25 veces menor), y `zh` no está entre los idiomas de carta, así que la pregunta para el camarero sale en inglés y no se miran los platos típicos.

## What Changes

- **El yuan en la carta.** Unlost reconoce 元, CNY, RMB y 人民币 como yuan, y el ¥ como yuan cuando la carta está en chino (sigue siendo yen en las demás). La tabla fija del cambio lleva también CNY, con su fecha, para cuando no hay internet. El servicio web (Frankfurter) ya da CNY: comprobado el 14/12 (1 CNY = 0,139 €).
- **El chino como idioma de carta.** `zh` entra en los idiomas de carta, con las tres preguntas para el camarero en chino y la cocina china para los típicos.
- **La pregunta al camarero, traducida.** Detrás de la pregunta en el idioma de la carta va la misma en el idioma del perfil, entre paréntesis («这道菜含有麸质吗？ (¿Este plato lleva gluten?)»), para que el turista sepa qué enseña. Sale de la misma tabla fija.
- **Una carta preparada en chino** (`ejemplos/2-carta/carta_china_preparada.png`), dibujada por un script como la italiana: ocho platos en chino con una glosa en inglés, precios en yuanes, los números de alérgenos del reglamento y su leyenda en chino. Da los cuatro colores a Lucía y a Tom y tiene platos verdes para dibujar.
- **Una carta real en chino** (`ejemplos/2-carta/carta_deshixuan.jpg`), la del restaurante Deshixuan de Humen (Cantón), de Wikimedia Commons con licencia CC0. No pone alérgenos, así que lo esperado es un límite: todo gris o rojo y ningún plato para dibujar.
- **Un cuaderno aparte, `cuadernos/carta-otro-alfabeto.ipynb`**, generado por el script como los demás, con el pipeline de `2-carta`: Lucía y Tom con las dos cartas, los colores frente a lo esperado, «El 1» y «The second one» con la carta preparada, y su celda de métricas (matriz de colores y precision/recall del verde).
- **Después de Colab**: si sale bien, la carta preparada en chino entra en `2-carta` y en el cuaderno de entrega como un ejemplo más con una línea (dentro de las 950 palabras). Lo que falle se apunta como límite en la guía y en `decisiones.md`.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `carta`: el yuan como moneda de la carta, el chino como idioma de carta y los colores esperados de la carta preparada en chino.
- `notebook-entrega`: el cuaderno aparte de la carta con otro alfabeto.

## Fuera de alcance

- Coreano y otras escrituras. Commons no tiene una carta coreana con licencia revisada, y el chino ya prueba otro alfabeto y otra moneda. Añadir el coreano después es sumar KRW y `ko` a las mismas tablas.
- Leer alérgenos escritos con palabras o con iconos. El color sigue saliendo solo de los números del reglamento, así que una carta china real sale gris, y eso es lo que se enseña.
- Traducir los nombres de los platos. La voz los dice como los copia el modelo de visión.
- Tocar Whisper o el clasificador: se usan los audios que ya hay («¿Qué puedo pedir?», «What can I order?», «El 1» y «The second one»).
