# Tasks

Cada tarea que añade un archivo a `unlost/` lo añade también a `ORDEN` en `scripts/exportar_notebook.py` (lo exige `test_no_se_olvida_ningun_archivo_de_unlost`) y regenera el notebook.

## 1. Clasificador

- [x] 1.1 Las opciones de partida son `carta`, `cinta`, `control` y `album` (las deja así el cambio `control-en-vez-de-preparar`, unido el 08/12), y `album` pasa a `donde` en `unlost/clasificador.py` (opciones, pregunta al LLM, ejemplos resueltos y mensajes) y en `ejemplos/ejemplos.json`, con el criterio 10 como «¿Dónde estoy?» (Lucía) y otro con «Where am I?» (Tom) (decisión 7, supuesto 1). La spec quita «Elegir la funcionalidad por la frase», que deja el control, y la añade como «Elegir la funcionalidad por lo que pide el viajero». Hecho cuando `tests/test_clasificador.py` y `tests/test_asistente.py` pasan con `donde` en lugar de `album` (con sus tokens de Qwen, `don` · `de`), los mensajes nuevos en español y en inglés, ninguna aparición de `album` en `unlost/` ni en `tests/`, los audios `c10_donde_estoy.wav` y `c14_where_am_i.wav` en `ejemplos/` y `openspec validate f2-donde --strict` en verde.

## 2. Dónde estoy

- [x] 2.1 `unlost/donde.py` con la distancia por haversine entre puntos y la regla de duda con `UMBRAL_DUDA_KM = 25` (decisión 3, supuesto 3). Hecho cuando `tests/test_donde.py` pasa con la distancia Roma-Madrid (unos 1.365 km), 3 puntos juntos con probabilidad 0,006 (no duda, criterio 4), 3 puntos en Roma, Alemania y Francia (duda, con su motivo) y un punto justo por encima y por debajo del umbral.
- [x] 2.2 El nombre del punto con Nominatim, sin reserva sin conexión (decisión 4, supuesto 4). Hecho cuando `tests/test_donde.py` pasa con respuestas de mentira de Nominatim de Roma (con barrio) y de Madrid en inglés y sin barrio, y con un Nominatim que falla, que deja «Estás aquí.» y el motivo en `error_nombre`, sin red.
- [x] 2.3 Las frases fijas por idioma, la de la duda y la de sin foto (decisión 6, supuesto 6). Hecho cuando `tests/test_donde.py` pasa con «Estás en Roma, cerca de Pigna.», «You're in Rome, near Pigna.», «Estás en Madrid.» sin barrio, la duda sin ninguna ciudad en el texto, y una comprobación de que `donde.py` no tiene nombres de sitios (criterio 6).
- [x] 2.4 El mapa con `staticmap` y GeoCLIP detrás de una función pequeña (decisiones 2 y 5, supuestos 2 y 5), y `geoclip` y `staticmap` en la celda de instalación del notebook. Hecho cuando los tests siguen en verde sin `geoclip`, `torch` ni `staticmap` instalados, y `tests/test_donde.py` pasa con un GeoCLIP y un staticmap de mentira (el dispositivo, `top_k=3`, el orden de los puntos y el primero encima en rojo). El pintor que falla (no hay mapa y se apunta por qué) se prueba en la 2.5, porque lo decide `donde(...)`.
- [x] 2.5 `donde(...)` junta las piezas, y `atender` lo llama cuando la elección es `donde` (con foto) o pide la foto (sin ella), con el bloque `donde` en el registro (decisiones 1 y 8, supuesto 7). Hecho cuando `tests/test_asistente.py` pasa con todos los modelos de mentira para el criterio 2 (Lucía y Tom), el 4 (duda), el 7 (registro con los 3 puntos, sus probabilidades, si dudó y por qué, y el nombre o por qué no lo hay) y sin foto, y los tests de antes en verde.

## 3. Demo y documentación

- [x] 3.1 `ejemplos/donde.json` con las fotos, los audios, el perfil y las coordenadas reales, y la parte de «¿Dónde estoy?» del cuaderno con la foto, el mapa, los km al sitio real y los límites del criterio 5 (decisión 9, supuesto 8). Hecho cuando `tests/test_exportar.py` pasa (los archivos de cada ejemplo existen, una celda por ejemplo y el texto de los límites está).
- [x] 3.2 README, `docs/guia.md`, `docs/decisiones.md` y el contexto de `openspec/config.yaml` con «¿Dónde estoy?» en lugar del álbum (qué hace, las piezas, la regla de duda, el nombre con Nominatim y lo que no hace). Hecho cuando la guía tiene su apartado, decisiones.md tiene las decisiones de este cambio con las opciones descartadas y ningún documento nombra el álbum como funcionalidad.

## 4. Comprobación a mano (la marca el autor)

- [x] 4.1 Grabar `c10_donde_estoy.wav` (Lucía) y `c14_where_am_i.wav` (Tom), guardar en `ejemplos/` las fotos del Panteón, Trevi, el tranvía 28 en Alfama, el Vicolo del Cedro, Callao y Brașov, y borrar `c10_diario_del_viaje.wav`.
- [x] 4.2 Ejecutar el notebook en Colab con GPU y comprobar que los criterios 1 a 10 de la base siguen dando lo esperado con `donde`, que los criterios 2 a 4 de la Historia 3 dan lo esperado con las fotos reales, que el umbral de 25 km separa bien las fotos que aciertan del callejón, que el mapa queda en `salidas/` y que GeoCLIP cabe en la T4 con Whisper, Qwen y EasyOCR. Resultado del 08/12, sin errores y todo cabe en la T4. Los criterios 1 a 10 dan lo esperado salvo el 6 (límite conocido) y la frontera entre cinta y control va bien. Las cinco fotos que aciertan caen de 0,2 a 2,2 km, y Brașov cae en Lecco a 1.256 km sin dudar, porque los 3 puntos salen juntos (la duda no saltó en ninguna). Trevi decía «Estás aquí» porque cayó en el Vaticano, y se arregló diciendo el país. La prueba a ciegas baja a 1 de 5. Todo queda como límite en el cuaderno y en `docs/decisiones.md`.

## Workflow follow-up

- Archivar antes `control-en-vez-de-preparar`, porque la spec de este cambio quita el requisito que añade el control.

- Abrir el PR de `f2-donde` a `main` para que lo revise Nikolas.
- Archivar el cambio cuando 4.2 esté marcada y el PR unido.
