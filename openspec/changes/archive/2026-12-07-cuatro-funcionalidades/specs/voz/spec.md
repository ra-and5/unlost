## MODIFIED Requirements

### Requirement: Contestar en voz alta en el idioma del perfil
El sistema SHALL convertir cada respuesta en un audio con gTTS en el idioma del perfil del viajero y devolver ese audio junto con el texto de la respuesta. Cada respuesta MUST guardarse en su propio archivo dentro de `salidas/`, con el nombre del audio de entrada, para que una petición no pise la salida de otra.

#### Scenario: 9. Respuesta hablada en español
- **GIVEN** que mi perfil dice que hablo español
- **WHEN** Unlost contesta
- **THEN** me lo dice en voz alta en español con gTTS

#### Scenario: Dos peticiones no se pisan
- **WHEN** Unlost contesta a `c1_que_puedo_comer.wav` y después a `c5_que_tiempo_hace.wav`
- **THEN** quedan `salidas/c1_que_puedo_comer.mp3` y `salidas/c5_que_tiempo_hace.mp3`, cada uno con su respuesta
