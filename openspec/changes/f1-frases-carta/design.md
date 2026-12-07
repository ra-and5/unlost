# Design

## Context

Ver proposal.md, «Why». La decisión 3 de `f1-carta` sigue en pie: el color sale solo de lo que pone la carta, nunca de lo que el modelo crea saber. Lo que cambia es quién lo lee. Con Qwen2.5-1.5B la extracción falló de las tres formas probadas, y las frases que más importan (las de salud) son pocas y fijas en cada idioma, como la leyenda de los números.

## Goals / Non-Goals

**Goals:**
- Que la carta preparada dé los colores esperados con Lucía y con Tom sin depender del LLM.
- Que cada color se explique con la frase de la tabla que lo sostiene.
- Que Qwen siga aportando en lo que la tabla no cubre, sin poder colar una cita que no habla de la restricción.

**Non-Goals:**
- Cambiar el modelo de la base o el clasificador.
- Una tabla de ingredientes completa.

## Decisions

1. **Una pieza nueva, `frases_carta.py`.** Tiene la tabla `FRASES_CARTA` y su lectura. Va después de `carta.py` y antes de `lectura_carta.py` en el notebook, porque usa `Plato` y la lectura la usa. Descartado meterla en `lectura_carta.py`, que ya pasa de 300 líneas. Desde el recorte del 07/12 tiene también la leyenda de los números, que antes estaba en `lectura_carta.py`, porque las dos dicen lo que lleva cada plato.
2. **La tabla, por restricción y por idioma (supuesto 1).** Para cada restricción, las frases que dicen que el plato es apto y las que dicen que no, en `it`, `es`, `en`, `fr`, `de` y `pt`. Para el gluten, solo frases explícitas («senza glutine», «contiene glutine»), porque «pasta» puede ser sin gluten. Para los frutos secos, las frases y los frutos que se nombran («pistacchio», «noci»), porque nombrarlos ya es decir que el plato los lleva. Para la dieta vegetariana, «vegetariano» y sus formas, y la carne y el pescado que se nombran («carne», «guanciale», «tonno»). Las palabras se buscan enteras y sin distinguir mayúsculas.
3. **Lo que niega no cuenta como que lo lleva.** Antes de buscar las frases de «no apto», se quitan las de «apto» y lo que va detrás de «senza», «sin», «without», «sans», «ohne» y «sem». Así «pasta senza glutine» no se lee como que lleva gluten, ni «senza carne» como carne.
4. **Lo que lleva gana.** Si en el mismo plato hay una frase de cada tipo, queda «no apto», como en la leyenda.
5. **Notas generales con su excepción (supuesto 2).** Una nota vale para todos los platos si habla de todos («tutti i piatti», «nessun piatto», «all dishes», «ningún plato»…). Si dice «nessun piatto» o parecido y nombra la restricción, o «tutti i piatti» con una frase de apto, los platos que la tabla deja en «no dice» pasan a apto con la nota como cita. Si la nota tiene una excepción («tranne», «except», «excepto», «salvo», «sauf», «außer», «exceto»), los números que vienen detrás no se tocan. Si tiene excepción y no se lee ningún número, la nota no se usa, porque no se sabe a quién excluye.
6. **El idioma, por las frases (supuesto 3).** Gana el idioma con más frases de la tabla encontradas que no comparte con otro. «vegetariano» vale para italiano, español y portugués y no desempata, «senza glutine» solo para italiano. Si no se encuentra ninguna, se usa el que diga Qwen, como antes.
7. **Qwen ya no lee la carta (recorte del 07/12).** Al principio, Qwen completaba lo que la tabla dejaba en «no dice», con una cita que tenía que estar en la carta y nombrar la restricción. La comparación de modelos de la 6.2 dio 0 de 7 con Tom en los tres modelos y como mucho 3 de 7 con Lucía, así que con el recorte del código lo que dice cada plato lo lee solo el código, y lo que la tabla no aclara sale gris con su pregunta al camarero. Qwen solo dice qué platos son típicos del destino.
8. **El orden en `ver_carta`.** La tabla, las notas para todos y la leyenda de los números (que solo puede pasar de «no dice» a apto o poner «no apto»). El idioma de la carta sale de las frases. Si no se sabe, la pregunta al camarero sale en inglés.
9. **El intento con Qwen 1.5B, en el notebook.** Antes de los ejemplos, una celda de texto cuenta las tres formas probadas el 07/12 y lo que salió, con las respuestas de Qwen tal cual. Es lo que se defiende: por qué la tabla.
10. **Comparar modelos, en una celda aparte (supuesto 5).** Pasa la carta preparada por Qwen2.5-1.5B-Instruct, Qwen2.5-3B-Instruct y Qwen2.5-7B-Instruct en 4 bits, solo con el LLM y sin la tabla, y saca una tabla de modelo, platos acertados de 7 con Lucía y con Tom y tiempo de carga. Se ejecutó en Colab en la 6.2. Después, el 07/12, el autor decidió sacar su código del cuaderno de entrega a `cuadernos/comparar_modelos.ipynb`, que no se entrega, y dejar en la entrega solo el resultado en una celda de texto. Libera cada modelo antes de cargar el siguiente y al final deja otra vez el de la base. No cambia la decisión 3 ni el modelo de la base.

## Risks / Trade-offs

- [La tabla no generaliza a una frase que no tiene] → sale gris con su pregunta al camarero, que es el fallo seguro, o la cubre Qwen si cita bien.
- [«noce moscata» se lee como frutos secos] → como mucho, rojo de más.
- [Una nota mal leída por el OCR («tranne il n _ 7 .»)] → los números se buscan en lo que viene detrás de la excepción, aunque haya basura en medio.

## Migration Plan

Va en la rama `f1-carta`, encima de la leyenda, con los tests en verde en cada commit. Se archiva después de `f1-carta` y `f1-leyenda-alergenos`.

## Supuestos (aceptados por el autor el 07/12)

La tabla, que Qwen solo complete lo que falta y la celda de comparación los decidió el autor el 07/12. Los detalles los aceptó el mismo día, también que una nota con excepción solo se usa si se leen sus números, que nombrar un fruto seco o una carne cuenta como que el plato lo lleva y que el idioma sale de las frases que no comparten idioma.

1. **La tabla cubre gluten, frutos secos y dieta vegetariana en seis idiomas**, con los frutos secos y la carne y el pescado que se nombran.
2. **Una nota con excepción solo vale si se leen los números de la excepción.**
3. **El idioma sale de las frases que no comparten idioma.**
4. **La cita de Qwen tiene que nombrar la restricción.** Sin efecto desde el recorte del 07/12, porque Qwen ya no lee la carta.
5. **La comparación usa solo el LLM, sin la tabla**, para medir lo que aporta cada modelo.
