## ADDED Requirements

### Requirement: Avisar cuando sale tu maleta
Cuando la elección sea cinta y haya vídeo, el sistema SHALL buscar las maletas en los fotogramas, compararlas con la foto o la descripción de la maleta del perfil y avisar por voz, en el idioma del perfil, si aparece la suya y desde qué segundo. Solo MUST darla por suya si la ve en varios fotogramas seguidos, y el estado MUST decidirlo el código con umbrales.

#### Scenario: 1. Sale la tuya
- **GIVEN** que Lucía tiene la foto de su maleta en el perfil y su maleta pasa por la cinta en el segundo 8
- **WHEN** dice «¿Ya sale mi maleta?» con el vídeo
- **THEN** Unlost dice que ha salido, la marca en verde y apunta en el registro desde qué segundo la ve

#### Scenario: 2. No sale
- **WHEN** su maleta no pasa en el vídeo
- **THEN** Unlost dice que todavía no la ve y no marca ninguna en verde

#### Scenario: 3. Con la descripción, en inglés
- **GIVEN** que Tom solo tiene la descripción «black suitcase with a yellow ribbon»
- **WHEN** dice «Is my suitcase out yet?» con el vídeo
- **THEN** Unlost funciona igual con el texto y contesta en inglés

#### Scenario: 4. Una parecida
- **WHEN** pasa una maleta que se parece pero no llega al umbral de ser la suya
- **THEN** sale amarilla y Unlost pide comprobarla, sin decir que es la suya

#### Scenario: 5. Un fotograma suelto
- **WHEN** una maleta solo pasa el umbral en un fotograma suelto
- **THEN** Unlost no avisa

### Requirement: No inventar
El sistema MUST NOT afirmar nada sin vídeo o sin saber cómo es la maleta.

#### Scenario: 6. Sin vídeo
- **WHEN** elige cinta y no hay vídeo
- **THEN** Unlost pide ver la cinta

#### Scenario: 7. Sin maleta en el perfil
- **GIVEN** que el perfil no tiene foto ni descripción de la maleta
- **THEN** Unlost dice que no sabe cómo es la maleta y pide que la describa o le haga una foto

### Requirement: Registro de la cinta
El sistema SHALL apuntar en el registro los fotogramas analizados, la mejor puntuación, el segundo en que aparece la maleta y los umbrales.

#### Scenario: 8. Registro
- **WHEN** Unlost atiende una petición de la cinta
- **THEN** la línea del registro lleva un bloque `cinta` con esos datos
