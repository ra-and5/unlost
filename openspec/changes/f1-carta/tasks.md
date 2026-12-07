# Tasks

Cada tarea que añade un archivo a `unlost/` lo añade también a `ORDEN` en `scripts/exportar_notebook.py` (lo exige `test_no_se_olvida_ningun_archivo_de_unlost`) y regenera el notebook.

## 1. Cambio de moneda

- [x] 1.1 `unlost/cambio.py` con la conversión por Frankfurter, la tabla `CAMBIO_FIJO` de reserva con su fecha y el origen («web» o «fijo») de cada cambio (decisión 5, supuesto 2). Hecho cuando `tests/test_cambio.py` pasa con un servicio de mentira que responde (criterio 5, «12 € ≈ 10,01 £») y otro que falla o no tiene la moneda (criterio 6, sale «fijo» con su fecha), sin red.

## 2. Reglas de la carta

- [x] 2.1 `unlost/carta.py` con el color de cada plato a partir de lo que la carta dice de cada alérgeno y de la dieta (`sí`, `no` o `no dice`) y del precio convertido, con su motivo (decisión 4, supuestos 5 y 10). Hecho cuando `tests/test_carta.py` pasa con un test por criterio 1, 2, 3 y 4 con Lucía, el 5 con Tom y uno de un plato sin precio.
- [x] 2.2 La pregunta para el camarero con sus plantillas por idioma y alérgeno o dieta (decisión 7, supuesto 7). Hecho cuando `tests/test_carta.py` pasa con «Questo piatto contiene glutine?» para el criterio 4, una pregunta por cada idioma de las plantillas y la vuelta al inglés para un idioma sin plantilla.
- [x] 2.3 La recomendación hablada compuesta por el código, con la línea del LLM filtrada (decisión 8, supuestos 6 y 11). Hecho cuando `tests/test_carta.py` pasa con el criterio 7 en español y en inglés, el criterio 8 (una línea que nombra el gluten o un ingrediente se descarta y el plato se recomienda sin ella), el máximo de 3, el caso sin típicos y el caso sin verdes.
- [x] 2.4 La línea de Qwen no puede nombrar ningún ingrediente, ni en el prompt ni en el filtro (criterio 8). Sale de la prueba con Qwen 1.5B del 07/12, que dijo «tonnarellis italianos con queso y pimienta». Al volver a probarlo salieron dos fallos más. Qwen copiaba el idioma del ejemplo del prompt (a Tom le hablaba en español) y nombraba ingredientes en italiano («baccalà»). Por eso el ejemplo va en el idioma de la voz, se descarta la línea en otro idioma y la tabla de ingredientes tiene también los italianos. Hecho cuando `tests/test_carta.py` pasa con esa línea descartada, una sin «con», una en inglés, una con «baccalà», una en español para Tom y «un plato típico de pasta romana» aceptada, y `tests/test_lectura_carta.py` con el prompt que prohíbe los ingredientes y su ejemplo en el idioma de la voz.
- [x] 2.5 La voz dice todos los verdes, primero los típicos y después los demás del más barato al más caro, los tres primeros con su frase y el resto nombrados. Sale de la 6.2 en Colab, donde a Lucía solo le decía el cacio e pepe y a Tom dos de sus cuatro verdes, porque solo se recomendaban los que Qwen daba por típicos. Hecho cuando `tests/test_carta.py` pasa con el carciofi que Qwen no da por típico, los cuatro verdes de Tom y el orden.
- [x] 2.6 Descartar la línea de Qwen que repite una palabra del nombre del plato, aunque cambie la terminación (criterio 8). Sale de la 6.2 en Colab, donde dijo «un plato típico de tonnarella» para «Tonnarelli cacio e pepe». Hecho cuando `tests/test_carta.py` pasa con esa línea descartada y con «un plato típico de pasta romana» aceptada.

## 3. Leer la carta de la foto

- [x] 3.1 `unlost/lectura_carta.py` con la agrupación de líneas del OCR en platos, por números (E), con el LLM (A) y por posición (B) si la respuesta del LLM no vale, con la caja de cada plato y su precio y moneda (decisiones 2 y 6, supuesto 1). Hecho cuando `tests/test_lectura_carta.py` pasa con líneas de OCR de mentira para los tres caminos, una respuesta del LLM que deja fuera una línea con precio, repite una línea o no es válida (pasa a B) y el método apuntado.
- [x] 3.2 La extracción con el LLM de lo que dice la carta de cada alérgeno y de la dieta, y su idioma, aceptando solo lo que cita tal cual (decisión 3, supuesto 4). Hecho cuando `tests/test_lectura_carta.py` pasa con el criterio 8 (el LLM dice «lleva gluten» sin cita en la carta y sale «no dice»), una cita que sí está, una nota general de la carta y un idioma sin plantilla.
- [x] 3.3 La foto que no vale, decidida por el código (decisión 9). Hecho cuando `tests/test_lectura_carta.py` pasa con el criterio 9 para un OCR sin ningún precio y para uno con la confianza media por debajo del umbral, con su motivo.
- [x] 3.4 Los modelos de verdad detrás de funciones pequeñas, EasyOCR y la generación con Qwen, con el cargador de Qwen compartido con el clasificador (decisión 12, supuesto 3). Hecho cuando los tests siguen en verde sin EasyOCR ni torch instalados y la celda de instalación del notebook añade `easyocr`.
- [x] 3.5 Ordenar las líneas del OCR por renglones, juntar los trozos cercanos del mismo renglón y cortar cada plato numerado donde hay un hueco de más de una línea. Sale de pasar EasyOCR por `carta_preparada.png` el 07/12, donde el precio quedaba unos píxeles más alto que el nombre y caía en el plato anterior, el «7» se leía aparte de «Tiramisù» y el último plato se llevaba los títulos y la nota del pie. Hecho cuando `tests/test_lectura_carta.py` pasa con las líneas reales de ese OCR (siete platos, cada uno con su precio, y los títulos y la nota como notas generales).
- [x] 3.6 Reconocer la moneda escrita con letras («16,00 euro»), que usa `carta_da_enzo.jpg` y con la que no se leía ningún precio. Hecho cuando `tests/test_lectura_carta.py` pasa con «16,00 euro» y «15,50 Euro».
- [x] 3.7 Reconocer el número del plato con un espacio antes del punto («7 . Tiramisù»). Sale de la 6.2 en Colab con la carta preparada sin ligaduras, donde solo se leían 6 platos de 7 porque el OCR leyó así el 7 y el tiramisù se pegaba al abbacchio. Hecho cuando `tests/test_lectura_carta.py` pasa con las líneas reales del OCR de la carta nueva (siete platos) y con «7.», «7 .», «7)», «7 )» y «7».
- [x] 3.8 No tomar como precio un número que va justo detrás de un paréntesis, una barra o de otro número con coma, porque es una lista de alérgenos que el OCR leyó sin cerrar. Sale de Rione 13 en la 6.2, con precios falsos como 6,71 o 121. Decidido el 07/12: Rione 13 queda como límite conocido (cuatro columnas, foto en ángulo y una leyenda de unos 8 píxeles que el OCR no lee ni ampliada) y solo se hace esta regla. Hecho cuando `tests/test_lectura_carta.py` pasa con las listas tal cual las leyó el OCR en Rione 13 y con los precios de verdad detrás de una lista cerrada.

## 4. Foto marcada y asistente

- [x] 4.1 `unlost/imagen.py` pinta un recuadro del color de cada plato, el «?» de los grises y el precio convertido, y guarda la foto en `salidas/<nombre del audio>.jpg`. Hecho cuando `tests/test_imagen.py` pasa con una imagen pequeña generada en el test, comprobando el color de un píxel del borde de cada recuadro y la ruta de salida.
- [x] 4.2 `atender` llama a `ver_carta` cuando la elección es `carta` y hay imagen, `Respuesta` gana `imagen_respuesta` y el registro gana el bloque `carta` (decisiones 10 y 11, supuesto 8). Hecho cuando `tests/test_asistente.py` pasa con una petición de carta con todos los modelos de mentira (respuesta hablada, foto marcada y criterio 10 con cada plato, su color y su motivo en el registro), la carta sin imagen y los tests de antes en verde (los cuatro que esperaban «Vale, miro la carta.» sin foto pasan a esperar que Unlost pida verla, por el supuesto 8).

## 5. Demo y documentación

- [x] 5.1 Los ejemplos de la carta en `ejemplos/carta.json` y el cuaderno de la carta en dos partes (supuesto 9). «Cómo funciona», con `carta_preparada.png` y los colores esperados de Lucía y de Tom plato a plato, «Pruebas con cartas reales de Roma», con las cuatro cartas reales, y el cartel del metro para el criterio 9. `ver_ejemplo` enseña la foto marcada y compara los colores con los esperados, y las salidas llevan el nombre del audio y el de la foto para que la misma pregunta con varias cartas no se pise. Hecho cuando `tests/test_exportar.py` pasa (los archivos de cada ejemplo existen, una celda por ejemplo de la carta y los colores decididos) y `tests/test_asistente.py` pasa con dos cartas que no se pisan.
- [x] 5.2 README y `docs/guia.md` con la carta (qué hace, las piezas nuevas, las reglas del color, el cambio con reserva y lo que no hace). Hecho cuando la guía tiene el apartado de la carta con sus decisiones y el README pone la carta como hecha con tests.

## 6. Comprobación a mano (la marca el autor)

- [x] 6.1 Hacer las fotos y grabar los audios de la demo de la carta (supuesto 9) y guardarlos en `ejemplos/`. Están la carta preparada por nosotros (`carta_preparada.png`), cuatro cartas reales de Roma, el cartel del metro y los audios `c11` (Lucía), `c12` (Tom) y `c13` (cartel).
- [ ] 6.2 Ejecutar el notebook en Colab y comprobar que los criterios 1 a 10 dan lo esperado con las fotos reales, que la foto marcada queda en `salidas/` y que el OCR, Whisper y Qwen caben juntos en la T4.

## Workflow follow-up

- Abrir el PR de `f1-carta` a `main` para que lo revise Nikolas.
- Archivar el cambio cuando 6.2 esté marcada y el PR unido.
