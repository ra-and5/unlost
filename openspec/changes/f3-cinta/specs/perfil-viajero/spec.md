## ADDED Requirements

### Requirement: Cómo es la maleta del viajero
El perfil SHALL poder guardar la foto de la maleta del viajero, una descripción corta o las dos. Los dos campos MUST ser opcionales, para que un perfil sin maleta siga siendo válido.

#### Scenario: Perfiles de la demo
- **WHEN** se cargan los perfiles de la demo
- **THEN** Lucía tiene la foto y la descripción de su maleta y Tom solo la descripción, en inglés

#### Scenario: Perfil sin maleta
- **WHEN** se crea un perfil sin foto ni descripción de la maleta
- **THEN** el perfil es válido y la cinta pide cómo es la maleta
