# Decisiones de Unlost

Una fila por decisión, para la presentación y la defensa. El detalle (alternativas descartadas, riesgos y supuestos) está en el `design.md` de cada cambio. Al unir cada rama a `main`, quien la ha hecho añade aquí sus decisiones. Las pruebas que salieron mal también entran, porque explican por qué se decidió lo que vino después.

## Cambio común, las cuatro funcionalidades (06/12)

Detalle en [`design.md`](../openspec/changes/archive/2026-12-07-cuatro-funcionalidades/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 06/12 | El clasificador elige entre `carta`, `cinta`, `preparar` y `album`, más `ninguna` y `duda` | Son las cuatro funcionalidades elegidas el 04/12. `preparar` y no `maleta`, para que la palabra «maleta» de la frase no empuje hacia la cinta | Una palabra corta y distinta por opción hace falta porque el LLM puntúa esa palabra | Decisión 1 |
| 06/12 | La cinta y preparar se separan por la situación (esperar la maleta en el aeropuerto o hacerla en casa), no por palabras clave | Las palabras clave no generalizan, y las dos hablan de maletas | | Decisión 2 |
| 06/12 | `atender` recibe una sola `imagen`, foto o vídeo, y cada funcionalidad decide cómo leerla | La base no necesita saber qué es | | Decisión 3 |
| 06/12 | Cada salida se guarda con el nombre de su audio en `salidas/` | Antes cada petición pisaba la anterior, y la entrega necesita la salida de cada ejemplo | Con la carta se añadió el nombre de la foto, porque la misma pregunta va con varias cartas | Decisión 4 |
| 06/12 | ❌ Primera prueba en Colab, sumando los tokens de cada opción | | 6 de 9 criterios y 1 de 5 a ciegas. Tiraba a carta y cinta | Decisión 7 |
| 06/12 | Puntuar solo el primer token de cada opción | Es una sola pasada del modelo | ❌ No arregló nada, dio las mismas seguridades que sumando. La hipótesis de que la suma castigaba a las opciones largas era falsa. Se quedó por ser más simple | Decisión 7 |
| 06/12 | Diez frases resueltas en la pregunta al LLM (few-shot), ninguna de la demo ni de la prueba a ciegas | Marcan las fronteras que fallaban, cinta frente a preparar y ninguna frente a carta | 8 de 9 criterios y 3 de 5 a ciegas | Decisión 8 |
| 06/12 | ❌ «Mira mi maleta» sale cinta con 1,00 en vez de duda, y se queda como límite conocido | No se ajusta la pregunta al caso que se evalúa | Un LLM pequeño puede equivocarse con mucha seguridad. El umbral no lo frena, pero queda en el registro | Risks |

## La carta sin sustos (`f1-carta`, 07/12)

> Lo que leía la carta (EasyOCR, la leyenda de la foto y la tabla de frases) se sustituyó el 09/12 por Qwen3-VL (última sección). Estas filas se quedan porque explican por qué se cambió.

Detalle en [`design.md`](../openspec/changes/archive/2026-12-08-f1-carta/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 07/12 | La carta en cuatro piezas pequeñas, `cambio.py`, `carta.py`, `lectura_carta.py` e `imagen.py` | Cada modelo detrás de una función pequeña y nada de archivos larguísimos | | Decisión 1 |
| 07/12 | Los platos se juntan por su número (E), con el LLM si no hay números (A) y por posición si el LLM falla (B). **Sustituida el 09/12:** Qwen3-VL da la caja de cada plato | El número lo sugirió el profesor, y la reserva por posición evita quedarse sin platos | | Decisión 2 |
| 07/12 | El color lo deciden reglas en código, primero la salud y después el precio, y lo que la carta no aclara sale gris con la pregunta para el camarero | La salud no puede depender de lo que el modelo crea saber | | Decisiones 3, 4 y 7 |
| 07/12 | Cambio de moneda con Frankfurter y una tabla fija de reserva con su fecha | Gratis y sin clave, y sin internet Unlost sigue funcionando | | Decisión 5 |
| 07/12 | La recomendación hablada la escribe el código, y el LLM solo dice qué es cada plato y de dónde viene | Que la voz no hable de ingredientes que la carta no dice | | Decisión 8 |
| 07/12 | La línea de Qwen en la voz no puede nombrar ningún ingrediente, ni en el prompt ni en el filtro | ❌ Con Qwen 1.5B salió «tonnarellis italianos con queso y pimienta», y el filtro solo miraba alérgenos y la dieta | La línea solo dice qué es el plato y de dónde viene, «un plato típico de pasta romana». ❌ Al probarlo, Qwen copió el idioma del ejemplo del prompt (a Tom le habló en español) y dijo «baccalà». El ejemplo va ahora en el idioma de la voz y se descarta la línea en otro idioma o con ingredientes en italiano. Si no queda línea válida, se recomienda el plato sin ella | Decisión 8, tarea 2.4 |
| 07/12 | Tom pasa de 25 £ a 12 £ por plato | Con 25 £ todo le salía verde y no se veía el amarillo | | Criterio 5 |
| 07/12 | ❌ Primera prueba de EasyOCR con la carta preparada | | Los precios caían en el plato anterior (el OCR los deja unos píxeles más altos que el nombre), el «7» se leía aparte de su plato y el último plato se llevaba la nota del pie. Se arregló leyendo por renglones, juntando trozos cercanos y cortando el plato en un hueco grande | Tarea 3.5 |
| 07/12 | Reconocer la moneda escrita con letras («16,00 euro») | La carta de Da Enzo no tenía ningún precio legible | | Tarea 3.6 |
| 07/12 | ❌ 6.2 en Colab con la carta preparada sin ligaduras | | Los colores de los platos leídos salieron bien, pero solo se leían 6 de 7. El OCR leyó «7 . Tiramisù», con un espacio antes del punto, y el plato 7 se pegaba al 6. Ahora el número del plato admite ese espacio | Tarea 3.7 |
| 07/12 | La voz dice todos los verdes, primero los típicos y después del más barato al más caro, los tres primeros con su frase y los demás nombrados | ❌ En Colab solo recomendaba los que Qwen daba por típicos, y a Lucía se le callaba el carciofi y a Tom dos de sus cuatro verdes | Qwen ordena, pero no puede decidir qué se calla | Decisión 8, tarea 2.5 |
| 07/12 | Se descarta la línea de Qwen que repite una palabra del nombre del plato | ❌ En Colab dijo «un plato típico de tonnarella» para los tonnarelli y pasó el filtro | Se compara la raíz, porque Qwen cambia la terminación | Tarea 2.6 |
| 07/12 | El cuaderno de la carta en dos partes, cómo funciona con una carta preparada por nosotros y pruebas con cuatro cartas reales de Roma | La carta preparada demuestra cada regla, y las reales enseñan lo que pasa fuera del laboratorio | Las cartas reales fallan por columnas, fotos torcidas, precios por sección e iconos que el OCR no lee | Supuesto 9 |

## La leyenda de alérgenos por números (`f1-leyenda-alergenos`, 07/12)

> Lo que leía la carta (EasyOCR, la leyenda de la foto y la tabla de frases) se sustituyó el 09/12 por Qwen3-VL (última sección). Estas filas se quedan porque explican por qué se cambió.

Detalle en [`design.md`](../openspec/changes/archive/2026-12-08-f1-leyenda-alergenos/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 07/12 | Si la carta trae la leyenda del Reglamento (UE) 1169/2011, un plato con su lista de números y sin el de la alergia no la lleva, y con el número sí | Dos de las cuatro cartas reales ponen así los alérgenos, y sin leerlos casi todo salía gris | | Decisiones 1 a 4 |
| 07/12 | El número de cada alergia se lee de la leyenda de la foto, no se supone el orden del reglamento. **Sustituida el 09/12:** se usa la tabla fija del reglamento, porque la leyenda de Rione 13 no se leía | Algunas cartas lo cambian | | Decisión 1 |
| 07/12 | Un plato sin números se queda en gris | Puede que el OCR no los haya leído, y adivinar sería verde sin que la carta lo diga | | Decisión 5 |
| 07/12 | Las líneas de la leyenda se apartan antes de juntar los platos | En una carta numerada se pegaban al último plato y lo dejaban en rojo | Salió en el primer test con una carta entera | Decisión 6 |
| 07/12 | ❌ 3.1 en Colab con las dos cartas reales que traen leyenda. Se deja como límite de las fotos reales, sin cambiar el código | | Rione 13 no lee la leyenda, sus letras miden unos 8 px. Voglia di Pizza sí lee «(1) glutine» y lo aplica al tiramisù, pero a Lucía le sale gris porque la carta no dice si es vegetariano, y la parmigiana sale como no vegetariana por un «Pollo» de otra línea. La leyenda resuelve el alérgeno, no la dieta, y en una foto real el OCR puede pegar a un plato palabras de otro | Tarea 3.1 |

## Las frases claras de la carta (`f1-frases-carta`, 07/12)

> Lo que leía la carta (EasyOCR, la leyenda de la foto y la tabla de frases) se sustituyó el 09/12 por Qwen3-VL (última sección). Estas filas se quedan porque explican por qué se cambió.

Detalle en [`design.md`](../openspec/changes/archive/2026-12-08-f1-frases-carta/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 07/12 | ❌ Qwen 1.5B con toda la carta de golpe | | Devolvió 3 platos de 7 y citó «contiene frutta a guscio» para decir que el carciofi no es vegetariano. A Lucía solo le salió bien un plato, y a Tom ninguno | Proposal |
| 07/12 | ❌ Qwen 1.5B plato a plato | | Encontraba la frase buena, pero le ponía «no dice» | Proposal |
| 07/12 | ❌ Qwen 1.5B puntuando sí, no o nada, como el clasificador | | Casi al azar. A «contiene glutine» le dio «no» | Proposal |
| 07/12 | Las frases claras («senza glutine», «contiene glutine», «vegetariano», «carne», «pistacchio») las lee el código con una tabla en seis idiomas, y Qwen solo completa lo que falta. **Sustituida el 09/12:** solo cuentan los números de alérgeno | Un modelo de 1,5B encuentra la frase pero no sabe qué significa, y las frases de salud son pocas y fijas | Con el OCR de verdad y sin LLM, la carta preparada da los 7 colores esperados con Lucía y con Tom | Decisiones 2 a 4 |
| 07/12 | Las notas que valen para todos los platos se aplican respetando su excepción («tranne il n. 7») | La carta preparada solo dice así lo de los frutos secos | Una nota con excepción y sin números no se usa | Decisión 5 |
| 07/12 | La cita de Qwen tiene que nombrar la restricción | Qwen citaba frases de la carta que hablaban de otra cosa | Se quitó con el recorte del código, cuando Qwen dejó de leer la carta | Decisión 7 |
| 07/12 | Una celda compara Qwen 1.5B, 3B y 7B en 4 bits con la carta preparada, sin cambiar la base | Saber cuánto aporta un modelo mayor antes de decidir nada | ❌ En Colab (T4), solo con el LLM: 1.5B acierta 1 de 7 con Lucía y 0 de 7 con Tom y carga en 7 s, 3B 3 y 0 en 108 s, 7B en 4 bits 2 y 0 en 406 s. Un modelo mayor no arregla la lectura, y eso justifica la tabla de frases, que acierta 7 de 7 con los dos | Decisión 10 |
| 07/12 | A Qwen se le pasan también las notas generales de la carta | Tom sacaba 0 de 7 con los tres modelos, y la nota del pie es lo único que dice que sus platos del 1 al 6 no llevan frutos secos | ❌ Con la nota, Qwen 1.5B sigue dando 0 de 7 en la CPU. Responde con los nombres de los platos como claves en vez de «frutos secos» | Tarea 2.3 |

## El recorte del código de la carta (07/12)

Detalle en las tareas 5.1 a 5.6 de [`tasks.md`](../openspec/changes/archive/2026-12-08-f1-frases-carta/tasks.md) y en los `design.md` de [`f1-carta`](../openspec/changes/archive/2026-12-08-f1-carta/design.md), [`f1-leyenda-alergenos`](../openspec/changes/archive/2026-12-08-f1-leyenda-alergenos/design.md) y [`f1-frases-carta`](../openspec/changes/archive/2026-12-08-f1-frases-carta/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 07/12 | Recortar la carta de 1.062 a 745 líneas sin perder ningún criterio. La frase de la voz la escribe el código y Qwen solo dice qué platos son típicos. Qwen deja de leer lo que dice cada plato y de agrupar las líneas en platos. Se junta lo repetido, se acortan los docstrings y cada archivo hace una cosa (`lectura_carta.py` lee la foto, `frases_carta.py` lo que dice cada plato y `carta.py` decide) | El profesor avisó en clase de que el código largo generado por IA se nota (comprobaciones de más, archivos enormes) y de que tiene que ser lo más simple posible para defenderlo. Y la comparación de modelos en Colab dijo que Qwen no lee la carta: 1.5B acierta 1 de 7 con Lucía y 0 de 7 con Tom, 3B 3 y 0, y 7B en 4 bits 2 y 0 | Casi todo lo que se quitó eran comprobaciones de lo que decía Qwen. Si el código lee y decide, sobran. Con el OCR de verdad, la carta preparada sigue dando 7 de 7 con Lucía y con Tom | Tareas 5.1 a 5.6 |
| 07/12 | Qwen dice si un plato es típico de la cocina del país del idioma de la carta, no del destino del perfil, y la voz lo dice en el idioma del viajero («típico de Italia», «a typical Italian dish») | ❌ En la comprobación del recorte, a Tom, que va a Lisboa, le salió la amatriciana «typical of Lisboa» con una carta romana | Lo típico depende de la carta que tienes delante, no de adónde viajas | Supuesto 6 de `f1-carta`, tarea 5.7 |

## ¿Dónde estoy? (`f2-donde`, 08/12)

Detalle en [`design.md`](../openspec/changes/archive/2026-12-09-f2-donde/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 08/12 | ¿Dónde estoy? sustituye al álbum del viaje, y `album` pasa a `donde` en el clasificador | GeoCLIP es un modelo propio como pieza principal y la posición sale solo de la foto, que es el reto técnico | `donde` empieza por `don`, un token que no comparte con ninguna otra opción | Decisión 7 |
| 08/12 | La duda sale de la distancia entre los 3 puntos de GeoCLIP, con un umbral de 25 km, y no de su probabilidad | La probabilidad del primero sale siempre entre 0,006 y 0,038, porque GeoCLIP la reparte entre 100.000 puntos. 25 km es un área metropolitana. Descartados 10 km (dudaría dentro de la misma ciudad) y 50 km (dejaría pasar Madrid y Alcalá, a 30 km) | Un error seguro, con los 3 puntos juntos en otro sitio, no se puede cazar así. Va como límite en el cuaderno | Decisión 3 |
| 08/12 | El nombre lo pone Nominatim (OpenStreetMap), la ciudad y el barrio en el idioma del perfil, y «cerca de» es el barrio, nunca el monumento | GeoCLIP se equivoca en uno o dos km, y nombrar el sitio más cercano sonaría preciso y sería falso. Descartado preguntar a Qwen, que se lo inventaría | | Decisión 4 |
| 08/12 | Sin reserva sin conexión para el nombre. Si Nominatim falla, «Estás aquí.» con el mapa | Se propuso `reverse_geocoder` para decir la ciudad sin red. El autor la quitó, porque sin red gTTS tampoco habla y era una dependencia y un camino de código más | | Decisión 4 |
| 08/12 | El mapa es un PNG de `staticmap` con el fondo de OpenStreetMap y los 3 puntos | Queda en `salidas/` y se ve igual en el cuaderno entregado. Descartados `folium` (HTML que se carga de internet y puede verse en blanco en la entrega) y matplotlib sin fondo (no se entiende a escala de ciudad) | | Decisión 5 |
| 08/12 | Las frases son plantillas del idioma, y un test comprueba que `donde.py` no nombra ningún sitio | El criterio 6, nada preparado para los ejemplos | | Decisión 6 |
| 08/12 | ❌ Dos pruebas en local que no valían | | La de la Puerta del Sol (0,4 km) era el azulejo con el nombre escrito, que CLIP puede leer, y la del callejón de Trastevere (1.067 km, en Alemania) era una captura del mapa de OpenStreetMap, no una foto. Se cambiaron por una azotea de Callao y el Vicolo del Cedro. Hay que abrir las fotos, no elegirlas por el título | Supuesto 8 |
| 08/12 | Dos fotos nuestras en la demo, Callao y Brașov, además de las de Wikimedia Commons | Las fotos famosas pueden estar en el entrenamiento de GeoCLIP, y acertarlas puede ser memoria. Las nuestras no están en internet | | Supuesto 8 |
| 08/12 | ❌ 4.2 en Colab (T4) con las seis fotos. La duda por distancia no se toca y queda como límite | | Panteón a 0,6 km, Trevi a 2,2 km, Alfama a 0,8 km, Callao (nuestra) a 0,2 km y Vicolo del Cedro a 0,3 km. Brașov (nuestra) cayó en Lecco (Italia), a 1.256 km, sin dudar, con los 3 puntos a 0,5 km entre sí y la probabilidad más alta de todas (0,038). Los 3 mejores puntos de GeoCLIP salen siempre juntos, también cuando se equivoca, así que la duda no saltó en ninguna foto | Tarea 4.2 |
| 08/12 | Si Nominatim no da ciudad, Unlost dice el país, sin zona | ❌ El punto de Trevi (41.9037, 12.4575) cayó dentro del Vaticano, un país sin ciudad. Nominatim solo dio el país y el barrio, y Unlost dijo «Estás aquí». Ahora dice «Estás en Ciudad del Vaticano» | Cada país rellena la dirección a su manera | Decisión 4 |
| 08/12 | ❌ La prueba a ciegas baja de 3 de 5 a 1 de 5 con carta, cinta, control y donde, y no se retoca | No se ajustan los ejemplos de la pregunta a la prueba que se evalúa | libre_2 («Me están choriendo») sale carta, y libre_3, libre_4 y libre_5 salen duda. Con cuatro opciones el modelo de 1,5B duda más. Duda es el fallo seguro, carta para libre_2 no | Tarea 4.2 |

## El control de seguridad (`f2-control`, 09/12)

Detalle en [`design.md`](../openspec/changes/archive/2026-12-09-f2-control/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 09/12 | Tres modelos, cada uno para una cosa: OWLv2 dice dónde hay objetos, CLIP qué es cada uno y DINOv2 si es el mismo antes y después | El YOLO de la asignatura no tiene cartera, llaves ni cargador. OWLv2 se equivoca de nombre (llamó «headphones» al cinturón) | `owl.py` y `vectores.py` los usará también la cinta | Decisión 1 |
| 09/12 | Se compara con DINOv2 y no con OWLv2 por imagen ni con CLIP | OWLv2 daba casi 1 a las llaves también cuando no estaban, y CLIP separaba peor (0,75 frente a 0,81) | | Decisión 3 |
| 09/12 | Emparejamiento uno a uno, primero las parejas más parecidas | Si había dos móviles y vuelve uno, el otro tiene que faltar | Lo que no se sabe es cuál de los dos ha vuelto | Decisión 3 |
| 09/12 | Verde desde 0,45, rojo por debajo de 0,35 y gris en medio | En la prueba en local lo que estaba dio de 0,48 a 0,98 y lo que faltaba de 0,18 a 0,27. Mejor gris («compruébalo») que rojo por error | El margen por arriba es pequeño y sale de una sola bandeja | Decisión 4 |
| 09/12 | Un trozo rojo metido más de 0,3 en un objeto verde pasa a gris | OWLv2 no corta igual las dos fotos. Con las fotos a 1.600 px un trozo del mando dio 0,26 con todo en la bandeja | Unlost dice «Comprueba el mando del coche» en vez de «Lo tienes todo», nunca al revés | Decisión 4 |
| 09/12 | Un objeto es «de más» si no se parece a nada de antes y no está metido en un objeto reconocido | ❌ Con una sola regla salían tres falsos avisos con todo en la bandeja (trozos del llavero, el borde de las llaves y la clavija de los auriculares) | Hacen falta las dos reglas | Decisión 5 |
| 09/12 | Cada nombre se dice una vez, con el peor estado de sus objetos | El llavero sale en tres cajas, y por voz no tiene que repetirse | | Decisión 7 |
| 09/12 | La foto se endereza (EXIF) y se guarda una copia derecha en `salidas/` antes de marcarla | ❌ Las fotos del móvil salían tumbadas y las cajas no coincidían | | Decisión 9 |
| 09/12 | Los imports de `unlost` van en una línea, y un test compila cada celda del cuaderno | ❌ La primera vez en Colab, el import del control en varias líneas dejó los nombres sueltos al exportar y dio error de sintaxis | Los tests no lo veían porque prueban los archivos, no el cuaderno | Tarea 4.3 |
| 09/12 | ✅ 4.3 en Colab (T4) con las fotos de la bandeja | | Las cuatro fotos dieron lo esperado. Antes nombró los 7 objetos. Sin las llaves, las llaves y los dos trozos del mando dieron 0 y dijo «Te faltan las llaves y el mando del coche». Con todo, de 0,51 a 0,93 y «Lo tienes todo». Sin objetos de más en ninguna | Tarea 4.3 |

## La carta con Qwen3-VL (`carta-qwen-vl`, 09/12)

Detalle en [`design.md`](../openspec/changes/archive/2026-12-09-carta-qwen-vl/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 09/12 | La carta la lee Qwen3-VL-4B-Instruct mirando la foto entera, en lugar de EasyOCR, la tabla de frases y el agrupado de líneas en platos. El modelo copia en JSON y el código decide | Con las cartas reales el OCR mezclaba columnas, no llevaba el precio de la sección a cada plato, no leía las leyendas de 8 px y pegaba a un plato palabras de otro. Se descartó pedirle al modelo los alérgenos ya traducidos («gluten»), porque la salud dependería de él | Rione 13 tiene 56 platos: Qwen3-VL lee 55, todos con su precio bien, porque se corta en el máximo de 6.000 tokens. Los alérgenos, bien en 36 de 49 platos. Con el OCR no se leía ninguno | Decisiones 1 y 2 |
| 09/12 | Los números de alérgeno se traducen con la tabla fija del Reglamento (UE) 1169/2011 y no con la leyenda de la foto. Lo que no es un número del 1 al 14 se ignora y se apunta | La leyenda de Rione 13 no se leía, y el modelo leyó «4pz» como alérgeno | Una carta con otro orden saldría mal. Queda como límite | Decisión 3 |
| 09/12 | Un plato sin alérgenos escritos sale gris, nunca verde | Puede que la carta no los ponga o que el modelo no los vea | Un plato al que le falta un número no se puede detectar (La gialla sin el 8, Napoli sin el 14). Por eso Unlost pide siempre confirmarlo con el camarero | Decisión 3 |
| 09/12 | El modelo dice si un plato es vegetariano y nombra el ingrediente que lo decide. Su «no» solo cuenta si el ingrediente está escrito en el plato | La parmigiana de Voglia di Pizza salía no vegetariana por un «Pollo» de otra línea | El «sí» no se puede comprobar en el texto y es el error peligroso, porque Lucía comería carne. Se deja así y va a los límites del cuaderno | Decisión 4, supuesto 4 |
| 09/12 | El modelo se carga en float16 solo al pedir la carta y se libera al acabar, también si falla | La T4 no tiene bfloat16, y en float16 ocupa unos 9 GB de los 15 | Se descartó 4 bits, porque añade bitsandbytes y no hace falta en memoria | Decisión 6 |
| 09/12 | Si la respuesta se corta en los 6.000 tokens, Unlost se queda con los platos que llegaron enteros y lo apunta | En local, Rione 13 necesitó unos 3.000 tokens sin cajas ni vegetariano, y perder la carta entera por un plato a medias no tiene sentido | El prompt pide el idioma y la moneda antes que los platos, para que lleguen aunque se corte | Decisión 7 |
| 09/12 | La carta preparada se rehace con un script, con la lista de números de cada plato y la leyenda al pie | La de antes decía los alérgenos con frases, y ahora solo cuentan los números | Las tagliatelle, sin números, salen grises también para Tom | Decisión 11 |
| 09/12 | Se deja de generar el cuaderno de comparación de modelos | Usaba el OCR y la tabla de frases, que ya no existen | El que había se queda tal cual, como constancia del código. No tiene salidas, y el resultado de la comparación está como texto en el cuaderno de entrega | Decisión 12, supuesto 9 |
| 09/12 | La foto entera, sin reducir | En local, con un máximo de 1.600 px de lado, las dos cartas no se redujeron y Rione 13 dio 2.048 tokens de imagen | | Supuesto 6 |
| 09/12 | ✅ 5.1 en Colab (T4) con la carta, dónde estoy y el control | | Sin errores y todo cabe en la T4. Qwen3-VL-4B carga en 108 s la primera vez y en unos 31 s las demás. Lee la carta preparada en 46-47 s, Rione 13 en 6 min 34 s y 6 min 32 s (cortada las dos veces en los 6.000 tokens, con 55 platos), Da Enzo en 1 min 49 s, Voglia di Pizza en 2 min, Mama Eat en 1 min 18 s y el cartel del metro en 3 s, que pide otra foto | Tarea 5.1 |
| 09/12 | ❌ La carta preparada da 6 de 7 con Lucía y con Tom, y se da por buena | Los Carciofi alla giudia salen grises porque Qwen3-VL no leyó su «(9)», y sin números la carta «no dice» si lleva gluten | El fallo va hacia el gris y no hacia el verde, así que queda como límite conocido en el cuaderno | Tarea 5.1, decisión 3 |

## Tras la S3 (10/12)

Lo que dijo el profesor está en la [guía](guia.md), sección 5.

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 10/12 | Fuera la cinta: Unlost se queda con tres funcionalidades | El profesor prefiere tres muy distintas y bien hechas antes que cuatro regulares, y veía la cinta como una extensión del control (OWLv2 + CLIP otra vez). Su rama solo tenía la propuesta | Descartados combinarla con el control (más de lo mismo y rehacer lo probado) y seguir con ella (la de más riesgo a 6 días de la entrega) | |
| 10/12 | El vídeo va en ¿dónde estoy? | Es la única donde el vídeo aporta información (varios ángulos) y no es un adorno. GeoCLIP es ligero y se reusa casi todo `donde.py` | Descartados el control (tres modelos por fotograma, manos que tapan, umbrales que rehacer) y la carta (Qwen3-VL tarda unos 6 min por foto) | |
| 10/12 | La carta dibuja el plato recomendado con un modelo de difusión, como «imagen orientativa» que nunca decide alérgenos | Lo propuso el profesor: un modelo pequeño de otro tipo (generativo) para que la carta no sea solo un LLM con *prompting* | Descartados traducir con Opus-MT (ya lo hace Qwen3-VL y es básico) y un modelo de audio (no encaja con la carta) | |

## Sin la cinta (`quitar-cinta`)

Detalle en [`design.md`](../openspec/changes/archive/2026-12-12-quitar-cinta/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 10/12 | Se quitan las dos frases resueltas de la cinta y no se ponen otras | Añadir una frase de equipaje que fuera ninguna sería escribir la pregunta pensando en los criterios 2 y 6, es decir, ajustarla a lo que se evalúa | | Decisión 1 |
| 10/12 | Los criterios 2 («¿Ya sale mi maleta?») y 6 («Mira mi maleta») esperan ninguna | Unlost ya no mira la cinta. El criterio 6 deja de ser el ejemplo de duda, que sigue cubierta por la charla del Barça y la duda con ninguna | El límite de c6 (cinta con 1,00) desaparece. Riesgo: «Mira mi maleta» puede salir control, porque la maleta de cabina pasa por el escáner. Se mira en Colab | Decisión 2 |
| 12/12 | ❌ 3.1 en Colab (T4), con `cuadernos/1-base.ipynb`. La maleta que sale control se queda como límite y la pregunta no se toca | Es lo decidido arriba, no ajustar la pregunta a los criterios. Sin foto, Unlost solo pide mirar la bandeja y no hace nada por su cuenta | 7 de 10 criterios. c2 «¿Ya sale mi maleta?» sale control con 0,96, c6 «Mira mi maleta» control con 0,77 y «Where am I?» duda (donde 0,63). A ciegas 1 de 5, como el 08/12: libre_2 pasa de carta a duda y libre_3 («Do I have everything in my suitcase?») de duda a control con 0,99. Sin la cinta, el modelo junta maleta con control, y con tanta seguridad que el umbral no lo frena | Tarea 3.1 |

## Cuadernos por partes (`cuadernos`)

Detalle en [`design.md`](../openspec/changes/archive/2026-12-12-cuadernos-por-partes/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 11/12 | Un cuaderno de trabajo por parte (la base, la carta, ¿dónde estoy? y el control), generado con las mismas piezas que el de entrega | ❌ Al probar `quitar-cinta`, ejecutar el cuaderno entero gastó el cupo de GPU de Colab y en CPU tardó horas, porque para ver el clasificador había que instalar y cargar también lo de las tres funcionalidades | Cada cuaderno lleva todo el código, porque definirlo tarda segundos y `asistente.py` necesita los nombres de todas las piezas. Lo que cambia es lo que instala, los ejemplos y las celdas que se ejecutan | Decisiones 1 y 2 |
| 12/12 | Los anexos van dentro del cuaderno de entrega y se entrega uno solo | El profesor pidió «el cuaderno», y el exportador lo monta sin escribir nada dos veces. Descartado entregar los cuadernos por partes como anexos (el profesor tendría que abrir cinco) | | Decisión 7 |
| 12/12 | La celda de los ejemplos pide solo los archivos que faltan de ese cuaderno y dice cuáles | Antes solo miraba si existía la carpeta, y con un archivo de menos salía el error confuso «rate must be specified» | | Decisión 4 |
| 12/12 | ❌ 4.1 en Colab. `1-base` corre en la T4 sin errores (sus números están en «Sin la cinta»), pero los enlaces «→ Anexo» y «↩ volver» no saltan dentro del cuaderno, solo abren otra pestaña con Control. Se arreglan en `cuaderno-final` | El supuesto 1 del design no se cumplió. Colab no sigue los enlaces a un `<a id>` | Una posible solución es quitar los enlaces y dejar los nombres de las secciones, que el índice lateral de Colab ya enlaza | Supuesto 1 |

## ¿Dónde estoy? con vídeo (`donde-video`)

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 12/12 | El ejemplo es el castillo de San Fernando (Alicante), con una foto y un vídeo girando desde el mismo sitio, en la parte principal | Un sitio nuestro, que no está en internet, y la foto sirve de comparación para ver si el vídeo aporta algo | | |
| 12/12 | ❌ 3.1 en Colab (T4) con el giro entero (14,8 s). La foto acierta a 1,0 km («Alicante, cerca de Casco Antiguo - Santa Cruz») y el vídeo duda | Coinciden 5 de 10 fotogramas y la regla pide más de la mitad. Los de la ciudad y el mar caen en Alicante a 1 km, y los de pinos y cielo se van a Barcelona, Málaga y Cádiz (de 390 a 542 km) | Un paisaje mediterráneo sin nada propio vale para cualquier costa. Un vídeo solo ayuda si casi todo el giro enseña algo del sitio, y cuando no, duda en vez de equivocarse. La regla no se toca: bajarla a «la mitad o más» sería ajustarla a este vídeo, y la probabilidad no sirve para pesar (0,006 en un fotograma de Alicante, 0,010 en uno de Barcelona) | Tarea 3.1 |
| 12/12 | El giro se corta en dos mitades (0 – 7,4 s, pinos y cielo, y 7,4 – 14,8 s, la ciudad y el mar), con `ffmpeg` en H.264 y sin sonido, y sustituyen al vídeo entero | Enseña con el mismo sitio y el mismo giro cuándo ayuda el vídeo y cuándo no, sin volver al castillo | | |
| 12/12 | ❌ 3.1 en Colab con las dos mitades. Dudan las dos: la 1.ª con 0 de 8 fotogramas en Alicante (Barcelona, Málaga e Ibiza) y la 2.ª con 3 de 8 (Melilla, Tarragona y Las Palmas). Se quedan así en el cuaderno | El fotograma de los 0 s cayó en Alicante con el vídeo entero y en Barcelona al volver a comprimirlo para cortarlo | Con fotogramas pequeños (464×832), comprimidos y movidos, GeoCLIP salta de una costa a otra, y la foto nítida (1200×1600) del mismo sitio acierta. Unlost duda en vez de equivocarse, que es el fallo seguro. Queda probar con otro vídeo de Alicante con un sitio más claro | Tarea 3.1 |

## La imagen del plato (`carta-plato`)

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 12/12 | **Elige el viajero.** Los verdes salen numerados en la foto y en la voz, Unlost pregunta si quiere ver alguno y dibuja el que diga por su número. Sustituye a la primera historia, que dibujaba el primer recomendado | Control del usuario: decide el viajero, no la máquina, y en una interfaz de voz «el 3» es lo natural. Solo verdes, porque no tiene sentido enseñar un plato que no puede comer | La spec cambió al escribirla, antes de programar nada. Es lo normal trabajando con SDD: se entiende lo que quieres al concretar los criterios | Historia |
| 12/12 | Unlost guarda la carta y la pregunta pendiente (estado del diálogo) y el número lo saca el código de lo que oye Whisper. Descartada una opción nueva «ver un plato» en el clasificador | «El 3» no significa nada sin la pregunta de antes, así que ningún clasificador puede entenderlo sin ese contexto. Y una quinta opción en el modelo de 1,5B, que ya junta maleta con control con 0,96, empeora el producto. Es lo mismo que hace el control, que guarda la bandeja entre dos peticiones | | |
| 12/12 | Se comparan en Colab SD-Turbo, SDXL-Turbo y SD 3.5 Medium con los 7 platos de la carta preparada, tal como los leyó Qwen3-VL (`cuadernos/comparar_plato.ipynb`, ejecutado en `evidencias/comparar_plato.ipynb`) | Cubren el más rápido (1 paso), el término medio y el que mejor entiende el texto, así que la comparación enseña el equilibrio entre velocidad y calidad. Descartados sin probar FLUX.1-schnell (unos 26 GB en fp16, no cabe en la T4), Sana (pide BF16, que la T4 no tiene, y su licencia es no comercial o de investigación) y SDXL-Lightning (casi igual que SDXL-Turbo) | Datos de las fichas de los modelos, sin medir aún en la T4 | |
| 12/12 | ❌ SD 3.5 Medium con el codificador T5 en 8 bits no cabe en Colab gratis y va sin T5 (`text_encoder_3=None`) | Se acabó la RAM (12,7 GB) tres veces: detrás de los otros dos modelos, solo, y cargándolo todo en la GPU. El T5 ocupa 9,5 GB y pasa entero por la RAM antes de cuantizarse | Sin T5 entiende la frase solo con sus dos CLIP, que leen hasta 77 tokens. Nuestras frases de plato son más cortas | `docs/resultados.json` |
| 12/12 | **SD 3.5 Medium (sin T5)** dibuja el plato. Descartados SD-Turbo y SDXL-Turbo | En la cuadrícula es el único que reconoce los 7 platos y no pinta nada que la carta no dice. SD-Turbo puso algo como marisco en el risotto vegetariano y SDXL-Turbo no reconoció los carciofi alla giudia y les puso setas a los del risotto. Tarda 15 s por imagen (los Turbo, 0,4 y 0,8 s), pero solo se dibuja el plato que elige el viajero, y ocupa 7,4 GB de GPU, que caben cuando Qwen3-VL ya ha soltado la suya | Para la carta pesa más que la imagen no contradiga a la carta que la velocidad. Aun así, la imagen es orientativa y nunca decide alérgenos | `docs/entrega/plato_modelos.jpg` |
| 12/12 | En la T4, con la carta preparada, **el plato elegido sale bien con Lucía y con Tom** | Whisper oyó «El Uno» y «The second one.», Unlost fue al plato de la carta anterior (los Tonnarelli cacio e pepe para Lucía y los Bucatini all'amatriciana para Tom) y SD 3.5 los dibujó con la franja de «Imagen orientativa». Carga 37 s (la primera vez 7 min, porque descarga 6,75 GB) y dibuja en 15 s, justo después de Qwen3-VL y sin quedarse sin memoria | La primera vez falló con un 401 de Hugging Face, porque Colab pidió el acceso al secreto `HF_TOKEN` con la ejecución ya empezada. Unlost dijo que no podía dibujar el plato y lo apuntó en el registro, como pide el criterio 9. Hay que dar el acceso antes de ejecutar, y lo pone el cuaderno | `cuadernos/2-carta.ipynb` |
| 12/12 | Los números de alérgenos de la descripción no van al modelo que dibuja | En Colab, Qwen3-VL copió «pomodoro (1, 3, 7)» en la descripción y la frase de SD 3.5 llevaba los números. El código quita los paréntesis que solo tienen números (`sin_alergenos`) | Al modelo que dibuja solo le sirven los nombres de los ingredientes | `unlost/plato.py` |
| 16/12 | ✅ La comparación se repite en Colab (T4) con el cuaderno al día, el token con `google.colab.userdata` y SD 3.5 Medium sin T5 como en `unlost/plato.py`, y se guarda ejecutada | La del 12/12 cargaba SD 3.5 con el T5 en 8 bits, que no cabe en la RAM de Colab gratis, y no quedó guardada | SD-Turbo 0,3 s por imagen, SDXL-Turbo 0,4 s y SD 3.5 Medium 15,0 s con 7,4 GB de GPU. La cuadrícula sale igual que `docs/entrega/plato_modelos.jpg`. Los tiempos de los Turbo cambian entre ejecuciones (0,4 y 0,8 s el 12/12, los que cita el cuaderno de entrega). El de SD 3.5 se mantiene en 15 s, y la elección no cambia | `evidencias/comparar_plato.ipynb` |

## Los cuadernos pulidos (`pulir-base` y `pulir-cuadernos`, 12-14/12)

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 12/12 | ✅ 3.1 de `pulir-base`: `cuadernos/1-base.ipynb` entero en un portátil con GPU (no en la T4), con las tarjetas, el WER, los tiempos y la matriz | El primer intento falló porque la celda de los ejemplos usaba `PASOS` y `OPCIONES`, que también existen en `plato.py` y `clasificador.py`, y el código de `unlost/` va después y los pisaba. Se renombraron y un test vigila que no se repita | WER del 0 % en las 40 palabras de los criterios, así que los fallos están en entender y no en oír, y no hace falta el `initial_prompt`. Una vez cargado, oír tarda 0,15 s, entender 0,06 s y hablar 0,32 s (medianas). La primera petición, 3,5 s más 5,2 s por cargar Whisper y Qwen. 8 de 15 en la diagonal, igual que en Colab (7 de 10 criterios y 1 de 5 a ciegas), con seguridades un poco distintas (c2 control 0,94, c6 0,75 y «Where am I?» donde 0,58). Los tres errores graves son maleta → control | Tarea 3.1 |
| 13/12 | `2-carta` en Colab (T4) con Da Enzo en la principal: la carta preparada 6 de 7 con Lucía y con Tom (los Carciofi en gris, como ya se sabía) y el cartel pide otra foto. Da Enzo dice que ningún plato está claro y que hay 7 para preguntar al camarero | Tres fallos: los dos platos sin dibujar (el permiso del `HF_TOKEN` salió a mitad del cuaderno y se agotó el tiempo), la voz de Tom con Rione 13 leyó 44 platos (11 s de audio) y en Da Enzo los rótulos grises con la pregunta entera se amontonaban y uno se salía de la foto. Arreglos: la primera celda del cuaderno pide el token, la voz dice como mucho 3 verdes y cuenta los demás («Hay 41 más en verde en la foto»), y en la foto el gris lleva solo «?», con la pregunta para el camarero en la tarjeta | Límite que se queda: Qwen3-VL coloca a veces la caja de un plato una fila más arriba. Tiempos de leer la carta: Da Enzo 148 s, Voglia 157 s, Mama Eat 116 s y Rione 13 unos 7 min 25 s | `cuadernos/2-carta.ipynb` |
| 13/12 | Una sola rama de trabajo a la vez: sale de `main` y se une antes de abrir otra | Con una rama encima de otra y un PR cada una (`pulir-carta`, `pulir-donde`, `pulir-control`) ya no se sabía qué estaba dónde. Los tres cuadernos fueron juntos en `pulir-cuadernos` (#14) | | |
| 14/12 | `2-carta` entero otra vez en Colab (T4) y los tres arreglos funcionan. Se dibujan los dos platos (Tonnarelli cacio e pepe para Lucía y Bucatini all'amatriciana para Tom), en Da Enzo los grises llevan solo «?» y Tom con Rione 13 dice 3 platos y «There are 41 more in green in the photo» | Antes salió un fallo nuevo: la celda del token cargaba `huggingface_hub` antes del `pip`, el `pip` lo actualizaba y `transformers` ya no se podía importar. Ahora la celda pregunta con `google.colab.userdata`, que no carga nada de Hugging Face | Rione 13 tardó 444 s en leerse. El primer plato tarda 174 s porque carga SD 3.5 y el segundo 52 s (el tiempo «hacer» de la tarjeta, carga incluida) | `cuadernos/2-carta.ipynb` |
| 14/12 | `3-donde` entero en Colab (T4) con el Panteón en la principal: Panteón a 0,6 km, Callao a 0,2, la foto del castillo a 1,0, Trevi a 2,2 y Vicolo del Cedro a 0,3 | Brașov sale en Lecco (1256 km) sin dudar, y las dos mitades del vídeo del castillo dudan, la 2.ª aunque su punto caía a 1,0 km. Tom con «Where am I?» se queda en la duda del clasificador (0,63) | Los límites ya conocidos se quedan. Se probarán vídeos nuevos del centro de Alicante | `cuadernos/3-donde.ipynb` |
| 14/12 | ❌ Los tres vídeos nuevos del centro de Alicante dudan, así que **el vídeo del castillo se queda** en la principal y la duda del vídeo, como límite | La Explanada y el puerto (1024×576, 11 s): el punto más votado cae entre la Costa Azul y Córcega, con fotogramas en la costa española y en California. El monumento con palmera (6,5 s): el más votado cae en la costa de Levante, pero otros fotogramas caen en el sur de Francia y en Argentina. El de noche (474×850): duda también | Un paseo con palmeras junto al mar se parece en todo el Mediterráneo y en California: GeoCLIP aprende el aspecto de un sitio, no el sitio. Lo que lo salva es algo único (el castillo de Santa Bárbara, el Panteón). Dudar es lo correcto aquí: no se equivoca con seguridad, pide otra foto | `cuadernos/3-donde.ipynb` |
| 14/12 | ✅ `4-control` entero en Colab (T4) con las dos parejas en la principal. Pareja 1: ve los 7 objetos y en la de después dice «Te faltan las llaves y el mando del coche» (parecido 0,00, en rojo). Pareja 2: «Lo tienes todo» | La foto de antes y la de después salen lado a lado, con la tabla de parecidos | Dos cosas para pulir en el cuaderno final: la tabla repite «a car key fob» (OWLv2 marca el llavero dos veces, la voz ya lo junta) y va con las frases en inglés que se le dan a OWLv2, no con el nombre en español. En la pareja 2 las llaves y el mando pasan justos (0,53 y 0,51) | `cuadernos/4-control.ipynb` |

## El cuaderno final y la comparación de lectores (`cuaderno-clase` y `comparar-lectura`, 15/12)

Detalle en el [`design.md`](../openspec/changes/archive/2026-12-16-cuaderno-clase/design.md) del cuaderno y en el [de la comparación](../openspec/changes/archive/2026-12-15-comparar-lectura/design.md).

| Fecha | Qué se decidió | Por qué | Lo que aprendimos | Detalle |
|---|---|---|---|---|
| 15/12 | Todo lo que se evalúa va dentro del cuaderno de entrega, sin límite de palabras: alternativas con cifras en tabla, métricas, límites, generalización y conclusiones | El profesor corrige con el cuaderno y pregunta «¿por qué este y no otro?». El límite de 1.400 palabras dejaba fuera las comparaciones | Los enlaces a `evidencias/` son un extra. El cuaderno tiene que sostenerse solo | `cuaderno-clase` |
| 15/12 | Se repite la comparación de cómo leer la carta con el código de hoy: EasyOCR + Qwen2.5 (1,5B, 3B y 7B en 4 bits) frente a Qwen3-VL (2B y 4B), cada uno cargado y liberado, con la misma pregunta y las mismas reglas | La del 07/12 no se guardó y medía la tabla de frases, que ya no existe | | Decisiones 1-5 |
| 15/12 | ✅ En Colab (T4), Qwen3-VL-4B es el único sin verdes falsos: 6 de 7 colores con cada perfil y 55 de los 56 platos de Rione 13 (se corta en los 6.000 tokens) | | Con OCR, un LLM mayor no arregla nada: el de 3B se inventa los alérgenos y el de 7B escribe los precios con coma (JSON que no vale) y se queda sin memoria con Rione 13. EasyOCR + 1,5B y Qwen3-VL-2B le dejan a Tom el tiramisú con pistacho en verde | `evidencias/comparar_lectura.ipynb` |
| 15/12 | Se quitan `cuadernos/comparar_modelos.ipynb` y la tabla del 07/12 | Ningún script lo generaba y llevaba código que ya no existe. Lo sustituye `comparar_lectura` | | |
| 15/12 | El texto del cuaderno se reescribe como apoyo para la defensa: una idea por frase, con la cifra y lo que significa | Se presenta celda a celda y no da tiempo a leer párrafos largos | Si solo cambia el texto no hay que volver a Colab: se regenera y se injertan las salidas | |
