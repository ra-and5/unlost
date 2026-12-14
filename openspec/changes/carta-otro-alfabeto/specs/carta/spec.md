## ADDED Requirements

### Requirement: El yuan en la carta
Cuando el modelo de visión devuelve como moneda de la carta 元, CNY, RMB o 人民币, el sistema SHALL tomarla como yuan (CNY) y MUST convertir sus precios a la moneda del perfil como cualquier otra. El ¥ MUST tomarse como yuan cuando la carta está en chino, y como yen (JPY) en cualquier otro caso. La tabla fija del cambio MUST tener el yuan, con su fecha, para que la conversión siga funcionando sin el servicio web.

#### Scenario: 5. Precio en yuanes
- **GIVEN** que soy Lucía (euros, 15 € por plato) y miro una carta china con un plato de 128 元
- **WHEN** Unlost pinta los platos
- **THEN** el precio aparece también en euros («128 元 ≈ 17,79 €» con el cambio del día) y el plato sale 🟡 amarillo porque pasa de mis 15 €

#### Scenario: 5b. El ¥ de una carta china
- **GIVEN** una carta en chino que escribe los precios con ¥
- **WHEN** Unlost lee la moneda
- **THEN** la toma como yuan y no como yen, y el registro apunta CNY

#### Scenario: 6. Yuan sin internet
- **GIVEN** que el servicio web del cambio no responde y la carta está en yuanes
- **WHEN** Unlost convierte los precios
- **THEN** usa el cambio fijo del yuan, el registro apunta «fijo» y su fecha, y los colores se deciden igual

### Requirement: El chino como idioma de carta
El sistema SHALL tratar el chino (`zh`) como un idioma de carta más: la pregunta para el camarero de cada plato gris MUST salir en chino, y los platos típicos MUST buscarse en la cocina china.

#### Scenario: 4. Pregunta al camarero en chino
- **GIVEN** que soy Lucía (sin gluten y vegetariana) y un plato de una carta en chino no dice sus alérgenos
- **WHEN** Unlost lo pinta
- **THEN** sale ⚪ gris y la pregunta para el camarero va en chino con su traducción («这道菜含有麸质吗？ (¿Este plato lleva gluten?)»), no en inglés

#### Scenario: 7. Típicos de la cocina china
- **GIVEN** una carta en chino con platos verdes
- **WHEN** Unlost recomienda
- **THEN** pregunta al modelo de lenguaje cuáles son típicos de la cocina china y, si alguno lo es, la voz lo dice («típico de China»)

### Requirement: La pregunta al camarero, traducida
La pregunta para el camarero SHALL llevar detrás, entre paréntesis, la misma pregunta en el idioma del perfil, sacada de la misma tabla fija, para que el viajero sepa qué enseña aunque no lea el idioma de la carta. Si la carta está en el idioma del perfil, MUST ir sin traducción.

#### Scenario: 4b. Sin traducción en su idioma
- **GIVEN** que soy Tom (inglés) y la carta está en inglés
- **WHEN** un plato sale gris
- **THEN** la pregunta va una sola vez («Does this dish contain nuts?»), sin paréntesis

### Requirement: La carta preparada en chino da los colores esperados
Con `carta_china_preparada.png`, que lleva ocho platos en chino con su glosa en inglés, precios en yuanes, los números de alérgenos de cada plato y su leyenda en chino, y con lo que devuelve de ella el modelo de visión, el sistema MUST dar a Lucía 🟢 en 1, 2 y 3, 🟡 en 4, 🔴 en 5, 6 y 7 y ⚪ en 8, y a Tom 🟢 en 1, 2 y 5, 🟡 en 4 y 6, 🔴 en 3 y 7 y ⚪ en 8.

#### Scenario: 6. Colores de la carta preparada en chino
- **GIVEN** el JSON que devolvió el modelo de visión con `carta_china_preparada.png`
- **WHEN** Lucía y Tom preguntan qué pueden pedir
- **THEN** a cada uno le salen sus colores esperados, y el 8, que no lleva números, sale gris para los dos

#### Scenario: 2. Dibuja un plato de la carta china
- **GIVEN** que Lucía acaba de leer la carta preparada en chino y tiene verdes numerados
- **WHEN** dice «El 1»
- **THEN** Unlost dibuja ese plato verde como imagen orientativa y la voz dice su nombre tal como está en la carta

### Requirement: Una carta china real sin alérgenos
Con una carta real en chino que no escribe los números de alérgenos, el sistema SHALL seguir sin adivinar: ningún plato MUST salir verde para una alergia que la carta no aclara, y sin verdes no queda pregunta pendiente ni plato para dibujar.

#### Scenario: 5. Carta de Deshixuan
- **GIVEN** la foto de la carta de Deshixuan (Humen), sin números de alérgenos
- **WHEN** Lucía y Tom preguntan qué pueden pedir
- **THEN** a Tom todo le sale ⚪ gris, a Lucía gris o 🔴 rojo cuando el nombre dice la carne, ninguno sale verde y la voz no pregunta qué plato quiere ver
