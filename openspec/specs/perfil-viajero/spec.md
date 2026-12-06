# perfil-viajero Specification

## Purpose

Guarda los datos del viajero que Unlost necesita para adaptar cada respuesta a quien la pide, con solo los campos que lee alguna funcionalidad.

## Requirements

### Requirement: Campos del perfil
El perfil del viajero SHALL tener exactamente estos campos: idioma, moneda, alergias, dieta, presupuesto por plato, destino, días de viaje y tipo de equipaje (cabina o facturada). Cada campo MUST estar justificado por la pieza o funcionalidad que lo lee.

#### Scenario: Perfil completo
- **WHEN** se crea un perfil con los ocho campos
- **THEN** el perfil se acepta y cada campo se puede leer por su nombre

#### Scenario: Equipaje no válido
- **WHEN** se crea un perfil con un tipo de equipaje que no es cabina ni facturada
- **THEN** el perfil se rechaza con un mensaje que dice qué campo está mal

#### Scenario: Idioma no admitido
- **WHEN** se crea un perfil con un idioma para el que Unlost no tiene mensajes
- **THEN** el perfil se rechaza con un mensaje que dice qué idiomas admite

### Requirement: Perfiles de la demo
El sistema SHALL incluir dos perfiles inventados y muy distintos entre sí, sin datos de ninguna persona real: uno en español que paga en euros y otro en inglés que paga en libras, con alergias y dieta diferentes.

#### Scenario: Dos perfiles distintos
- **WHEN** se cargan los perfiles de la demo
- **THEN** hay dos, con idioma, moneda, alergias y dieta distintos
