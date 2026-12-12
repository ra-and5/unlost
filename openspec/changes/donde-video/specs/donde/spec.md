## ADDED Requirements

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
