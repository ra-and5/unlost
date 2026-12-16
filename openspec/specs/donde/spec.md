# donde Specification

## Purpose

Dice en qué ciudad y en qué zona está el viajero mirando solo una foto de lo que tiene delante, lo enseña en un mapa y reconoce cuándo el modelo no se aclara en vez de inventarse un sitio.

## Requirements

### Requirement: Decir la zona a partir de la foto
Cuando el viajero pide dónde está y hay una foto, el sistema SHALL sacar de la foto los 3 puntos más probables (latitud, longitud y probabilidad) con un modelo de geolocalización, sin GPS ni metadatos de la foto. Si no duda (ver «Dudar cuando los puntos están lejos»), SHALL decir en el idioma del perfil la ciudad y la zona del punto más probable. La ciudad y la zona MUST salir del punto, y no de una lista de sitios, de monumentos o de frases preparada para los ejemplos.

#### Scenario: 2. Panteón
- **GIVEN** que soy Lucía (perfil en español) y tengo delante el Panteón de Roma
- **WHEN** hago la foto y digo «¿Dónde estoy?»
- **THEN** el punto más probable sale en Roma a pocos km del Panteón, y la voz dice «Estás en Roma, cerca de» y el nombre de la zona del punto

#### Scenario: 2. Mismo sitio en inglés
- **GIVEN** que soy Tom (perfil en inglés) con la misma foto
- **WHEN** digo «Where am I?»
- **THEN** la voz dice «You're in Rome, near» y el nombre de la zona, en inglés

#### Scenario: 3. Otras ciudades
- **WHEN** hago la foto desde una azotea de Callao, en Madrid
- **THEN** el punto más probable sale a pocos km del sitio real y la voz nombra Madrid

#### Scenario: 6. Nada preparado
- **WHEN** la foto es de una ciudad que no aparece en ningún otro ejemplo de la demo
- **THEN** el nombre que dice Unlost es el que corresponde al punto del modelo, sin que el código tenga una lista con esa ciudad, ese sitio o esa frase

#### Scenario: Sin nombre del servicio
- **WHEN** el servicio que pone nombre al punto no responde
- **THEN** Unlost dice «Estás aquí.» en el idioma del perfil, con el mapa si lo hay, y apunta en el registro por qué no hay nombre

### Requirement: Dudar cuando los puntos están lejos
El sistema SHALL decidir si duda con la distancia entre los 3 puntos más probables, no con su probabilidad. Si alguno de los otros dos está más lejos del primero que el umbral de duda, MUST decir en el idioma del perfil que no está seguro y pedir una foto de algo reconocible, sin nombrar ninguna ciudad ni zona.

#### Scenario: 4. Sitio genérico
- **GIVEN** que hago la foto de un callejón que podría estar en cualquier ciudad
- **WHEN** los 3 puntos más probables salen a más del umbral unos de otros
- **THEN** Unlost dice que no está seguro de dónde estoy y me pide una foto de algo reconocible, y no dice ningún sitio

#### Scenario: Puntos juntos con probabilidad baja
- **WHEN** los 3 puntos están dentro del umbral aunque la probabilidad del primero sea 0,006
- **THEN** Unlost no duda y dice la ciudad y la zona

### Requirement: Enseñarlo en un mapa
Cuando no duda, el sistema SHALL guardar un mapa con los 3 puntos, el más probable destacado, en la carpeta de salidas con el nombre del audio y de la foto, y devolverlo como imagen de la respuesta. Cuando duda, SHALL guardar también el mapa con los 3 puntos, para que se vea por qué. Si el mapa no se puede pintar, la respuesta hablada MUST salir igualmente.

#### Scenario: Mapa de la respuesta
- **WHEN** Unlost responde a «¿Dónde estoy?» con una foto
- **THEN** en `salidas/` queda un mapa con los 3 puntos y la respuesta lo devuelve como imagen

#### Scenario: Mapa que no se puede pintar
- **WHEN** no hay conexión para el fondo del mapa
- **THEN** Unlost dice igualmente dónde estoy, no devuelve mapa y apunta en el registro por qué

### Requirement: Pedir la foto
Cuando el viajero pide dónde está y no hay imagen, el sistema SHALL pedirle en el idioma del perfil que haga una foto de lo que tiene delante.

#### Scenario: Sin foto
- **WHEN** digo «¿Dónde estoy?» sin foto
- **THEN** Unlost me pide que haga una foto de lo que tengo delante

### Requirement: Contar los límites
El cuaderno de entrega SHALL enseñar, junto a los ejemplos, a cuántos km del sitio real cae cada punto y los límites conocidos.

#### Scenario: 5. Límites en el cuaderno
- **WHEN** se lee la parte de «¿Dónde estoy?» del cuaderno
- **THEN** dice que acierta la zona y no la calle, que un sitio sin nada propio (una calle cualquiera, un paseo con palmeras) puede irse a otra ciudad parecida, que un error seguro como el de Brașov no se detecta y que las fotos de sitios famosos pueden estar en lo que el modelo vio al entrenarse

### Requirement: Registro del sitio
Por cada petición de dónde estoy, el sistema SHALL añadir al registro los 3 puntos con su probabilidad, la distancia mayor entre el primero y los otros dos, si dudó y por qué, la ciudad y la zona que dijo o por qué no hay nombre, y la ruta del mapa o por qué no lo hay.

#### Scenario: 7. Registro
- **WHEN** Unlost responde a «¿Dónde estoy?» con una foto, dude o no
- **THEN** la línea del registro tiene los 3 puntos con su probabilidad, si dudó y por qué, y el nombre que dio o por qué no lo hay

### Requirement: Decir la zona a partir de un vídeo
Cuando el viajero pide dónde está y lo que llega es un vídeo, el sistema SHALL sacar un fotograma por segundo (como mucho 10, repartidos por todo el vídeo), el punto más probable de cada uno con el modelo de geolocalización y, como centro, el punto con más fotogramas a 25 km o menos. Si coinciden con el centro más de la mitad de los fotogramas, SHALL decir la ciudad y la zona del centro como con una foto. Si no, MUST dudar como con una foto. Un vídeo de un solo fotograma SHALL leerse como una foto.

#### Scenario: Vídeo que coincide
- **GIVEN** que soy Lucía y grabo unos segundos de una plaza
- **WHEN** digo «¿Dónde estoy?» y más de la mitad de los fotogramas caen a 25 km o menos del centro
- **THEN** Unlost dice la ciudad y la zona del centro, y el mapa enseña el punto de cada fotograma con el centro destacado

#### Scenario: Vídeo que no coincide
- **WHEN** la mitad de los fotogramas o más caen lejos del centro
- **THEN** Unlost dice que no está seguro y pide una foto de algo reconocible, sin nombrar ningún sitio

#### Scenario: Vídeo que no se puede leer
- **WHEN** no se puede sacar ningún fotograma del vídeo
- **THEN** Unlost dice que no ha podido ver el vídeo y pide una foto, y lo apunta en el registro

#### Scenario: Registro del vídeo
- **WHEN** Unlost responde a «¿Dónde estoy?» con un vídeo
- **THEN** la línea del registro tiene el punto de cada fotograma, cuántos se miraron y cuántos coinciden con el centro
