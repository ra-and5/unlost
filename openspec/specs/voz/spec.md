# voz Specification

## Purpose

Convierte lo que dice el viajero en texto y la respuesta de Unlost en voz, siempre en el idioma de su perfil y sin dejar que los modelos lo adivinen.

## Requirements

### Requirement: Transcribir en el idioma del perfil
El sistema SHALL transcribir el audio del viajero indicando al modelo de reconocimiento el idioma de su perfil. MUST NOT dejar que el modelo detecte el idioma por su cuenta.

#### Scenario: 7. Transcripción en español
- **GIVEN** que mi perfil dice que hablo español
- **WHEN** Unlost transcribe lo que digo
- **THEN** lo transcribe en español, sin adivinar el idioma

### Requirement: Contestar en voz alta en el idioma del perfil
El sistema SHALL convertir cada respuesta en un audio con gTTS en el idioma del perfil del viajero y devolver ese audio junto con el texto de la respuesta.

#### Scenario: 9. Respuesta hablada en español
- **GIVEN** que mi perfil dice que hablo español
- **WHEN** Unlost contesta
- **THEN** me lo dice en voz alta en español con gTTS
