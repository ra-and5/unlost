# Design

## Context

Ver proposal.md, «Why». En `f1-carta`, `leer_lo_que_dice` rellena `plato.dice` y `plato.citas` con lo que el LLM cita tal cual de la carta, y lo que no se cita es «no dice» (gris). La leyenda numerada no se cita con palabras en el plato, así que hoy todo lo de esas cartas sale gris. El principio del proyecto es que las reglas las hace el código, y la leyenda es justo una regla fija que se puede leer sin el LLM.

Las dos leyendas reales de la demo son así:

- `carta_voglia_di_pizza.jpg`. «Allergeni (1) glutine (2) crostacei (3) uova … (8) frutta guscio …», y los platos con «- 3, 7» al final.
- `carta_rione_13.jpg`. «Allergeni … ai sensi del Reg. Ue 1169/11 … 1. Cereali contenenti glutine come grano … 8. Frutta a guscio come mandorle …», y los platos con «(1, 3, 6, 7, 9, 12)».

## Goals / Non-Goals

**Goals:**
- Que un plato con lista de números salga verde, amarillo o rojo por su alergia cuando la carta trae la leyenda.
- Que se pueda explicar en la defensa con la lista del plato y la entrada de la leyenda que lo sostienen.
- Que sin leyenda o con una lista mal leída el fallo sea gris, nunca verde.

**Non-Goals:**
- Pasarle la leyenda al LLM. Lo hace el código.
- Cambiar cómo se agrupan los platos o cómo decide el color `carta.py`.

## Decisions

1. **La leyenda se reconoce por su cabecera y por sus entradas (supuesto 1).** Hay leyenda si alguna línea del OCR habla de alérgenos («allerg», «alérg», «alerg») o del reglamento («1169»). Entonces se busca, en cada línea, un número del 1 al 14 seguido justo de las palabras de un alérgeno del perfil («(1) glutine», «1. Cereali contenenti glutine», «(8) frutta guscio»). Se lee el número de la foto en vez de suponer el orden del reglamento, porque algunas cartas lo cambian.
2. **Palabras de la leyenda en una tabla por alergia (supuesto 2).** `PALABRAS_LEYENDA` tiene, para el gluten y los frutos secos, cómo se escriben en la leyenda en italiano, español, inglés, francés, alemán y portugués. Es vocabulario fijo del reglamento, no palabras sueltas de un plato, así que una tabla generaliza a otras cartas. Las palabras van justo detrás del número, para que «(5) peanuts» no cuente como «nuts». **Cambiado el 07/12, con el recorte del código.** La tabla propia de la leyenda se quita y la leyenda usa las palabras que nombran cada alergia en la tabla de frases (`FRASES_CARTA`, cambio `f1-frases-carta`), que ganan las formas del reglamento («cereali contenenti glutine», «frutta guscio»).
3. **Los números del plato, entre paréntesis o detrás de un guion (supuesto 3).** Se leen las listas «(1, 7, 12)» y «- 3, 7» del texto del plato. Una lista con algún número fuera del 1 al 14 no cuenta, y así «(2pz)», «- 7,00» o «14,50» no pasan por lista de alérgenos. Si un plato tiene varias listas, se juntan.
4. **Cómo se aplica, con la salud primero (supuesto 4).** Para cada alergia del perfil que está en la leyenda y cada plato con lista, el código decide «no apto» si el número está y «apto» si no está. «No apto» siempre se apunta. «Apto» solo se apunta si el plato estaba en «no dice», así que si el LLM citó que lo lleva, gana lo que lo lleva. La cita es la lista del plato y la entrada de la leyenda, por ejemplo «(1, 7) · (1) glutine».
5. **Plato sin números, «no dice» (supuesto 5).** Un plato sin lista sigue como estaba. Puede que no lleve ningún alérgeno, pero también que el OCR no haya leído sus números, y adivinar sería verde sin que la carta lo diga.
6. **Las líneas de la leyenda no son platos.** La cabecera y las líneas con dos o más entradas («(7) latte (8) frutta guscio») se apartan antes de agrupar los platos, porque en una carta numerada se juntarían con el último plato y sus números lo dejarían en rojo. Una entrada de la leyenda que el OCR lea sola en su línea sí puede caer en un plato, pero no trae lista de números entre paréntesis y no cambia su color. Las listas de números también se quitan del nombre del plato, para que la voz no diga «Tiramisù - 3, 7».
7. **Dónde va.** Tres funciones en `lectura_carta.py`, `leyenda_de_alergenos(lineas, perfil)`, `numeros_de_alergenos(texto)` y `aplicar_leyenda(platos, leyenda)`, y `ver_carta` llama a la última justo después de `leer_lo_que_dice`. El registro de la carta gana el campo `leyenda`, con cada alergia y su entrada, o vacío si no hay leyenda.

## Risks / Trade-offs

- [El OCR lee «(I)» o «(l)» en vez de «(1)»] → esa entrada no se encuentra y el plato sigue gris. Se mira en Colab con las dos cartas reales.
- [Las cartas de varias columnas mezclan líneas al agruparse los platos por posición] → la leyenda se busca en todas las líneas, no en los platos, así que no le afecta. Si una línea de la leyenda se cuela en un plato, sus números lo dejan en rojo, que es el fallo seguro.
- [Una carta pone los alérgenos detrás de un guion, «- 3, 7», sin precio en la línea] → el último número puede leerse como precio (pasa en `carta_voglia_di_pizza.jpg`, que pone un precio por sección). Se mira en Colab y queda como límite si pasa.
- [Un plato con un número que es otra cosa, como «(2)» de dos personas] → como mucho sale rojo de más, nunca verde de más.

## Migration Plan

Va en la rama `f1-carta`, encima de lo que ya está, con los tests en verde en cada commit. Se archiva después de `f1-carta`, porque añade a su capacidad `carta`.

## Supuestos (aceptados por el autor el 07/12)

Los puntos 1, 4 (la parte de que sin el número es apto y con el número no apto) y el alcance los decidió el autor el 07/12. Los detalles de cómo hacerlo los aceptó el mismo día, también que un plato sin números se queda en gris.

1. **Hay leyenda si una línea habla de alérgenos o del 1169**, y entonces se busca el número de cada alergia del perfil.
2. **La tabla de palabras de la leyenda** cubre gluten y frutos secos en seis idiomas.
3. **Listas de números entre paréntesis o detrás de un guion**, todas del 1 al 14.
4. **«No apto» gana siempre y «apto» solo rellena lo que estaba en «no dice».**
5. **Un plato sin números sigue en «no dice».**
