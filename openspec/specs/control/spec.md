# control Specification

## Purpose

Mira la bandeja del control de seguridad al dejarla en el escáner y al recogerla, y dice por voz si falta algo, marcando en la foto cada objeto en verde, rojo o gris, sin afirmar nada de una bandeja que no ha visto.

## Requirements

### Requirement: Guardar la bandeja antes del escáner
Cuando la elección sea control, haya foto y no haya ninguna bandeja guardada, el sistema SHALL detectar los objetos de la bandeja, nombrarlos por voz en el idioma del perfil, guardar la bandeja y dejar la foto marcada en `salidas/`.

#### Scenario: 1. Antes del escáner
- **GIVEN** que Lucía tiene en la bandeja un móvil, una cartera, unas llaves y un reloj
- **WHEN** dice «¿Está bien la bandeja?» con la foto de la bandeja
- **THEN** Unlost nombra los objetos que ve, guarda la bandeja y deja la foto marcada en `salidas/`

#### Scenario: 2. Aviso antes de pasar
- **GIVEN** que en la bandeja hay una botella
- **WHEN** Unlost guarda la bandeja
- **THEN** además avisa de que en muchos aeropuertos los líquidos van en bolsa y el portátil va aparte. El portátil no se detecta: ocupa más de un cuarto de la foto y se descarta, como la bandeja

### Requirement: Comparar la bandeja al salir del escáner
Cuando haya una bandeja guardada, el sistema SHALL buscar cada objeto de antes en la foto nueva y marcarlo verde si está, rojo si falta o gris si no está claro, decir por voz qué falta o qué hay que comprobar y borrar la bandeja guardada. El estado MUST decidirlo el código con umbrales.

#### Scenario: 3. Todo está
- **WHEN** todos los objetos de antes están en la foto de después
- **THEN** Unlost dice «Lo tienes todo» y todos salen en verde

#### Scenario: 4. Falta un objeto
- **WHEN** la cartera no está en la foto de después
- **THEN** Unlost dice «Te falta la cartera» y la cartera sale en rojo

#### Scenario: 5. Falta uno de dos iguales
- **GIVEN** que había dos móviles y vuelve uno
- **THEN** Unlost marca en rojo el que falta, no solo dice que falta un móvil

#### Scenario: 6. Algo que no estaba
- **WHEN** en la foto de después aparece un objeto que no estaba antes
- **THEN** Unlost avisa de que hay algo que no estaba en la bandeja y puede no ser suyo

#### Scenario: 7. No está claro
- **WHEN** la puntuación de un objeto queda entre los dos umbrales
- **THEN** sale gris y Unlost pide comprobarlo, sin decir que está ni que falta

### Requirement: No inventar
El sistema MUST NOT afirmar nada de una bandeja que no ha visto.

#### Scenario: 8. Sin bandeja guardada
- **GIVEN** que no hay ninguna bandeja guardada
- **WHEN** digo «¿Lo tengo todo?» con una foto de después
- **THEN** Unlost pide ver primero la bandeja antes de pasarla

#### Scenario: 9. La foto no vale
- **WHEN** en la foto no se detecta ningún objeto
- **THEN** Unlost dice que no ve los objetos de la bandeja y pide mirarla otra vez

### Requirement: Idioma y registro
El sistema SHALL responder en el idioma del perfil y apuntar en el registro cada objeto con su estado, su puntuación y la foto de la que sale.

#### Scenario: 10. En inglés
- **GIVEN** que el perfil de Tom está en inglés
- **WHEN** falta su cartera
- **THEN** Unlost dice «You're missing your wallet»

#### Scenario: 11. Registro
- **WHEN** Unlost atiende una petición del control
- **THEN** la línea del registro lleva un bloque `control` con el momento, cada objeto con su estado y su puntuación, los objetos de más y los umbrales
