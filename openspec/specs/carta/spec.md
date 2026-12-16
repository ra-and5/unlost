# carta Specification

## Purpose

Lee la carta de un restaurante en una foto y dice, plato a plato y según el perfil del viajero, qué puede comer, cuánto le cuesta en su moneda y qué es típico del sitio, sin adivinar lo que la carta no dice.

## Requirements

Los escenarios con la carta preparada describen lo que devuelve el modelo de visión en los tests (`tests/carta_preparada_qwen.json`), donde lee el «(9)» de los Carciofi. En el cuaderno de entrega Qwen3-VL no lo lee: los Carciofi salen grises y la numeración de los verdes cambia (los Tonnarelli son el 1 de Lucía).

### Requirement: Color de cada plato según el perfil
Cuando el viajero pide la carta y hay una foto de una carta, el sistema SHALL marcar cada plato con un color, en este orden de reglas: 🔴 rojo si la carta dice que lleva algo que el viajero no puede comer, ⚪ gris con «?» si la carta no aclara alguno de sus alérgenos o su dieta, 🟢 verde si puede comerlo y el precio no pasa de su presupuesto por plato, y 🟡 amarillo si puede comerlo pero se pasa.

#### Scenario: 1. Verde
- **GIVEN** que soy Lucía (celíaca, vegetariana, 15 € por plato) y miro una carta en italiano
- **WHEN** un plato está marcado en la carta como sin gluten y vegetariano y cuesta 12 €
- **THEN** sale con recuadro 🟢 verde

#### Scenario: 2. Amarillo
- **GIVEN** que soy Lucía y miro la misma carta
- **WHEN** un plato está marcado como sin gluten y vegetariano y cuesta 18 €
- **THEN** sale 🟡 amarillo, porque lo puedo comer pero se pasa de mis 15 €

#### Scenario: 3. Rojo
- **GIVEN** que soy Lucía y miro la misma carta
- **WHEN** la carta dice que un plato lleva gluten, o carne
- **THEN** sale 🔴 rojo, cueste lo que cueste

#### Scenario: 4. Gris, no se sabe
- **GIVEN** que soy Lucía y miro la misma carta
- **WHEN** «Tagliatelle ai funghi» no dice nada sobre el gluten
- **THEN** sale ⚪ gris con «?» en la foto, y la pregunta para el camarero en el idioma de la carta («Questo piatto contiene glutine?») va en la tarjeta del cuaderno y en el registro, sin adivinar si lleva gluten

### Requirement: Los colores salen solo de la carta
Los alérgenos de cada plato MUST salir solo de los números que pone la carta, y la dieta solo de un ingrediente que la carta escribe en el plato, nunca de lo que el modelo sepa del plato.

#### Scenario: 8. Los colores no salen de la memoria del modelo
- **GIVEN** que todo el mundo sabe que las tagliatelle llevan gluten, pero la carta no lo dice
- **WHEN** Unlost decide su color
- **THEN** el plato sale ⚪ gris, porque solo cuenta lo que pone la carta

### Requirement: Foto marcada
El sistema SHALL guardar la foto de la carta con un recuadro del color de cada plato, en la caja que da el modelo de visión, con el número y el precio en los verdes y solo «?» en los grises (con la pregunta entera los rótulos se amontonaban; la pregunta va en la tarjeta y en el registro), en `salidas/` con el nombre del audio de la petición y el de la foto, para que la misma pregunta con varias cartas no se pise. Un plato sin caja válida MUST decirse y registrarse igual, sin recuadro.

#### Scenario: Foto marcada en salidas
- **WHEN** Unlost responde a `c11_que_puedo_pedir.wav` con la foto `carta_preparada.png`
- **THEN** queda `salidas/c11_que_puedo_pedir_carta_preparada.jpg` con un recuadro por plato

#### Scenario: Plato sin caja
- **GIVEN** que el modelo devuelve un plato sin caja, o con una caja fuera de la foto
- **WHEN** Unlost marca la foto
- **THEN** ese plato no tiene recuadro, pero sale en la voz y en el registro con su color

### Requirement: Precio en la moneda del viajero
El sistema SHALL mostrar el precio de cada plato convertido a la moneda del perfil («12 € ≈ 10,01 £») y MUST decidir entre verde y amarillo con el precio convertido frente al presupuesto por plato del perfil. El cambio MUST pedirse a un servicio web con el cambio del día. Si el servicio no responde, MUST usarse un cambio fijo guardado en el código, con su fecha, y Unlost MUST seguir funcionando.

#### Scenario: 5. Precio en su moneda
- **GIVEN** que soy Tom (libras, 12 £ por plato, unos 14,40 €) y miro una carta con precios en euros
- **WHEN** Unlost pinta los platos
- **THEN** cada precio aparece también en libras («12 € ≈ … £») y el verde o el amarillo se decide con ese precio frente a mis 12 £

#### Scenario: 6. Cambio con reserva
- **GIVEN** que el servicio web del cambio no responde
- **WHEN** Unlost convierte los precios
- **THEN** usa el cambio fijo del código, sigue funcionando y el registro apunta que el cambio salió del código («fijo») y su fecha

### Requirement: Recomendación hablada
El sistema SHALL contestar por voz, en el idioma del perfil, diciendo como mucho 3 platos verdes, primero los típicos de la cocina del país del idioma de la carta, y por qué le va bien al viajero a cada uno. Si hay más verdes, MUST contarlos sin leerlos («Hay 41 más en verde en la foto»): con Rione 13 la voz leía 44 platos. El modelo de lenguaje MUST solo decir qué platos son típicos. Todo lo que se dice, también «típico de Italia», MUST escribirlo el código con lo que pone la carta y el perfil.

#### Scenario: 7. Recomendación hablada
- **GIVEN** que soy Lucía y la carta, en italiano, tiene un cacio e pepe verde
- **WHEN** Unlost contesta
- **THEN** me dice «Te recomiendo Cacio e pepe, típico de Italia: es vegetariano y no lleva gluten según la carta, y cuesta 12 €», y si soy Tom, «a typical Italian dish», aunque mi destino sea Lisboa

#### Scenario: 7b. Más de 3 verdes
- **GIVEN** que soy Tom y la carta de Rione 13 tiene 44 platos verdes para mí
- **WHEN** Unlost contesta
- **THEN** me dice 3 y después «There are 41 more in green in the photo»

#### Scenario: 8. La recomendación no habla de ingredientes
- **WHEN** el modelo de lenguaje responde qué platos son típicos, aunque añada algo como «tonnarellis italianos con queso y pimienta»
- **THEN** la voz solo dice lo que escribe el código, así que nunca nombra un ingrediente

### Requirement: Foto que no vale
Si la foto está borrosa o no es una carta, el sistema SHALL decirlo en el idioma del perfil y pedir otra foto, sin pintar ni inventarse ningún plato.

#### Scenario: 9. Foto que no vale
- **GIVEN** que miro un cartel del metro, o una carta tan borrosa que no se lee
- **WHEN** pregunto «¿Qué puedo pedir?»
- **THEN** Unlost dice que no ve una carta y pide otra foto, y el registro apunta el porqué (por ejemplo, «el modelo no encontró ningún plato con precio» o que su respuesta no era JSON)

### Requirement: Registro de cada plato
En la línea del registro de la petición, el sistema SHALL apuntar el modelo de visión y, de cada plato, su nombre, su precio, los alérgenos como los escribe la carta, los números que contó y lo que ignoró, si es vegetariano con su ingrediente, su color y el motivo del color, y de dónde salió el cambio de moneda («web» o «fijo») con su fecha.

#### Scenario: 10. Registro
- **WHEN** Unlost responde a una petición de la carta
- **THEN** cada plato queda en registro.jsonl con su color y el motivo («gris: la carta no dice si lleva gluten»), para poder enseñar en la defensa por qué pintó cada uno

### Requirement: La carta preparada da los colores esperados
Con `carta_preparada.png`, que lleva la lista de números de alérgenos de cada plato y su leyenda, y con lo que devuelve de ella el modelo de visión, el sistema MUST dar a Lucía 🟢 en 1 y 2, ⚪ en 3, 🔴 en 4, 🟡 en 5 y 🔴 en 6 y 7, y a Tom 🟢 en 1, 2 y 4, ⚪ en 3, 🟡 en 5 y 6 y 🔴 en 7.

#### Scenario: 6. Colores de la carta preparada
- **GIVEN** el JSON que devolvió el modelo de visión con `carta_preparada.png`
- **WHEN** Lucía y Tom preguntan qué pueden pedir
- **THEN** a cada uno le salen sus colores esperados, y el 3, que no lleva números, sale gris para los dos

### Requirement: La carta la lee un modelo de visión
Cuando el viajero pide la carta y hay una foto, el sistema SHALL pasar la foto entera a un modelo de visión. El modelo MUST devolver cada plato con su nombre, su precio y sus alérgenos tal como están escritos, y su descripción, junto con el idioma y la moneda de la carta. Si una sección pone el precio una sola vez, ese precio MUST llegar a cada plato de la sección.

#### Scenario: 1. Los platos de la foto entera
- **GIVEN** que miro la carta de Rione 13, con varias columnas y la lista de alérgenos al lado de cada plato
- **WHEN** pregunto «¿Qué puedo pedir?»
- **THEN** Unlost tiene cada plato con su nombre, su precio, sus alérgenos como los pone la carta («1, 7») y su descripción, sin mezclar platos de dos columnas

#### Scenario: 2. Precio por sección
- **GIVEN** que una sección de la carta dice «Pizze 9 €» y debajo pone tres pizzas sin precio
- **WHEN** Unlost lee la carta
- **THEN** las tres pizzas tienen precio de 9 €

#### Scenario: 2. Respuesta cortada
- **GIVEN** que la respuesta del modelo se corta en mitad de un plato, porque llega al máximo de tokens
- **WHEN** Unlost lee la respuesta
- **THEN** se queda con los platos que llegaron completos, no tira la carta entera, y el registro apunta que la respuesta se cortó

### Requirement: Alérgenos por los números del reglamento
El sistema SHALL traducir cada número de alérgeno de un plato con la tabla fija del Reglamento (UE) 1169/2011 (1 gluten … 14 moluscos), sin usar la leyenda que traiga la foto. Lo que no sea un número del 1 al 14 MUST ignorarse. Un plato con su lista de números lleva la alergia si el número está y no la lleva si no está. Un plato sin alérgenos escritos MUST contar como «no dice» para cada alergia, nunca como que no la lleva.

#### Scenario: 3. Número con la tabla del reglamento
- **GIVEN** que soy Tom (frutos secos) y un plato lleva escrito «1, 7, 8»
- **WHEN** Unlost decide su color
- **THEN** sale 🔴 rojo, porque el 8 es frutos secos en el reglamento, aunque el modelo haya leído otra cosa en la leyenda

#### Scenario: 4. Lo que no es un alérgeno se ignora
- **GIVEN** que soy Lucía (celíaca) y un plato lleva escrito «4pz, 3, 7»
- **WHEN** Unlost lee sus alérgenos
- **THEN** cuenta 3 y 7, ignora «4pz», la carta dice que no lleva gluten y el registro apunta lo ignorado

#### Scenario: 5. Sin alérgenos escritos, gris
- **GIVEN** que soy Tom y un plato no lleva ningún alérgeno escrito
- **WHEN** Unlost decide su color
- **THEN** sale ⚪ gris con la pregunta para el camarero, nunca 🟢 verde

### Requirement: Dieta con el ingrediente que la decide
Para la dieta del perfil, el modelo SHALL decir si cada plato es vegetariano (sí, no o no dice) y nombrar el ingrediente que lo decide. Si dice que no y ese ingrediente no aparece en el nombre ni en la descripción del plato, el sistema MUST tratarlo como «no dice». El ingrediente MUST quedar en el registro.

#### Scenario: 6. Ingrediente que no está en el plato
- **GIVEN** que soy Lucía (vegetariana) y el modelo dice que la parmigiana no es vegetariana por «pollo»
- **WHEN** «pollo» no aparece en el nombre ni en la descripción de la parmigiana
- **THEN** sale ⚪ gris con la pregunta para el camarero, y el registro apunta «pollo» y que no estaba en el plato

#### Scenario: 6. Ingrediente que sí está en el plato
- **GIVEN** que soy Lucía y el modelo dice que los bucatini no son vegetarianos por «guanciale»
- **WHEN** la descripción del plato dice «guanciale, pecorino, pomodoro»
- **THEN** sale 🔴 rojo, con el motivo «la carta dice que no es vegetariana» y «guanciale» en el registro

### Requirement: Confirmar con el camarero
Cada respuesta de la carta que no pida otra foto SHALL terminar, en el idioma del perfil, pidiendo al viajero que lo confirme con el camarero.

#### Scenario: 7. Siempre con el camarero
- **WHEN** Unlost contesta a Lucía con la carta, salgan los colores que salgan
- **THEN** la voz termina con «Confírmalo con el camarero antes de pedir», y a Tom con «Check with the waiter before you order»

### Requirement: El modelo de visión solo mientras se usa
El modelo de visión SHALL cargarse solo cuando se pide la carta, en media precisión, y MUST liberarse de la memoria de la GPU al acabar la petición, también si falla.

#### Scenario: 8. Carga y libera
- **GIVEN** que Unlost acaba de leer una carta
- **WHEN** la siguiente petición es «¿Dónde estoy?» o «¿Ya sale mi maleta?»
- **THEN** el modelo de visión ya no ocupa memoria de la GPU, y si nadie pide la carta nunca se carga

### Requirement: Los platos verdes llevan número
Al contestar a una petición de la carta, el sistema SHALL dar un número a cada plato verde, en el orden en que los dice la voz, y MUST usar el mismo número en la voz y en la foto marcada. Si hay algún verde, la respuesta SHALL preguntar, en el idioma del perfil y justo antes de pedir que lo confirme con el camarero, si quiere ver cómo es alguno, y MUST guardar los verdes con su número, su nombre y su descripción como pregunta pendiente. Si no hay ninguno, no pregunta y no queda ninguna pregunta pendiente.

#### Scenario: 1. Verdes numerados
- **GIVEN** que soy Lucía y miro la carta preparada, con los platos 1 y 2 verdes
- **WHEN** pregunto «¿Qué puedo pedir?»
- **THEN** la voz dice «el 1, Carciofi alla giudia» y «el 2, Tonnarelli cacio e pepe», en la foto sus recuadros llevan «1 ·» y «2 ·» delante del precio, y la voz termina con «Si quieres ver cómo es alguno, dime su número. Confírmalo con el camarero antes de pedir.»

#### Scenario: 5. Sin verdes no pregunta
- **GIVEN** que en la carta no hay ningún plato verde para mí
- **WHEN** Unlost contesta
- **THEN** no pregunta si quiero ver alguno y no queda ninguna pregunta pendiente

### Requirement: Dibujar el plato elegido
Si hay una pregunta pendiente, en lo que oye Whisper hay un número y el clasificador no elige otra funcionalidad, el sistema SHALL dibujar el plato verde con ese número con un modelo de difusión, a partir de su nombre y su descripción de la carta. La imagen MUST llevar escrito «Imagen orientativa» (en inglés, «Illustrative image») y la voz MUST decir que lo que lleva el plato lo dice la carta. La pregunta pendiente se mantiene, para poder ver otro.

#### Scenario: 2. Dibuja el que digo
- **GIVEN** que Unlost acaba de leerme la carta preparada
- **WHEN** digo «El 2»
- **THEN** Unlost dibuja los Tonnarelli cacio e pepe, guarda la imagen en `salidas/` con «Imagen orientativa» y dice «Así suele ser Tonnarelli cacio e pepe. Es una imagen orientativa: lo que lleva lo dice la carta. Si quieres ver otro, dime su número.»

#### Scenario: 3. Un número que no está
- **GIVEN** que la carta de antes tenía 2 verdes
- **WHEN** digo «El 9»
- **THEN** Unlost dice «No hay ningún plato con el número 9. Dime uno del 1 al 2.» y no dibuja nada

#### Scenario: 7. En inglés
- **GIVEN** que soy Tom y Unlost acaba de leerme la carta preparada
- **WHEN** digo «The second one»
- **THEN** Unlost dibuja el plato 2 y dice «This is what Tonnarelli cacio e pepe usually looks like. It's only an illustration: the menu says what's in it. If you want to see another one, tell me its number.»

### Requirement: Sin carta antes no se dibuja
El sistema MUST NOT dibujar ningún plato sin una pregunta pendiente. Una petición que no es un número, o que el clasificador da a otra funcionalidad, SHALL atenderse como siempre y borrar la pregunta pendiente.

#### Scenario: 4. Un número sin carta antes
- **GIVEN** que no hay ninguna pregunta pendiente
- **WHEN** digo «El 2»
- **THEN** Unlost lo atiende como cualquier otra frase y no dibuja nada

#### Scenario: 6. Otra petición
- **GIVEN** que hay una pregunta pendiente
- **WHEN** pregunto «¿Dónde estoy?» con una foto
- **THEN** Unlost contesta con ¿dónde estoy? y la pregunta pendiente se borra

### Requirement: La imagen no decide nada
La imagen del plato MUST NOT cambiar el color de ningún plato ni la recomendación, y la voz al enseñarla MUST NOT nombrar ingredientes ni alérgenos. Todo lo que dice la escribe el código.

#### Scenario: 8. Solo es orientativa
- **WHEN** el modelo dibuja algo que la carta no dice (por ejemplo, marisco en un plato vegetariano)
- **THEN** el plato sigue con su color y la voz solo dice su nombre y que la imagen es orientativa

### Requirement: El modelo de difusión solo mientras se usa
El modelo de difusión SHALL cargarse solo al dibujar un plato, en media precisión y sin el codificador T5, y MUST liberarse de la memoria de la GPU al acabar, también si falla. Si falla, Unlost SHALL decirlo y pedir que se pregunte al camarero cómo es el plato.

#### Scenario: 9. Carga, dibuja y libera
- **WHEN** Unlost dibuja un plato, salga bien o falle
- **THEN** el modelo deja la GPU al acabar, y si ha fallado la voz dice «No he podido dibujar el plato. Pregúntale al camarero cómo es.» y el registro apunta el error

### Requirement: Registro del plato dibujado
En la línea del registro de la petición, el sistema SHALL apuntar un bloque `plato` con el número, el nombre, la frase que se le dio al modelo, el modelo, los segundos de carga y de dibujo, la ruta de la imagen y el error si lo hubo.

#### Scenario: 10. Registro
- **WHEN** Unlost dibuja un plato
- **THEN** registro.jsonl tiene el bloque `plato` con «Tonnarelli cacio e pepe», su frase y cuánto tardó, para enseñar en la defensa qué se le pidió al modelo

### Requirement: Comparación de lectores de la carta
El repo SHALL tener un cuaderno que compare cinco formas de leer la carta (EasyOCR con Qwen2.5-1.5B, 3B y 7B en 4 bits, Qwen3-VL-2B y Qwen3-VL-4B) con la carta preparada y Rione 13. Cada lector MUST cargarse, leer las dos cartas y liberarse antes del siguiente, y su respuesta MUST pasar por las mismas reglas que Unlost (`platos_de_la_respuesta` y `pintar`). Con la carta preparada MUST medir, por perfil, los platos leídos, los colores bien, los verdes falsos y los precios bien, y por lector el tiempo de carga, el de lectura y la memoria de GPU.

#### Scenario: 1. Un verde falso
- **GIVEN** que un lector deja en verde la amatriciana para Lucía, que la carta marca con gluten
- **WHEN** se mide ese lector
- **THEN** la tabla le cuenta un verde falso con Lucía

#### Scenario: 2. Un lector que se cuelga
- **GIVEN** que un lector pasa del tiempo máximo leyendo Rione 13
- **WHEN** se ejecuta la comparación
- **THEN** se queda con los platos que llegaron completos, lo apunta como cortado y sigue con el siguiente lector
