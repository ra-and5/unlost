# Design

## Context

Ver proposal.md, «Why». En `main` están la base y la carta. `atender(audio, perfil, imagen=None)` transcribe, el clasificador elige entre `carta`, `cinta`, `control`, `album` y `ninguna` (el control sustituyó a `preparar` el 08/12) con Qwen y un umbral de 0,7, y la carta se resuelve en `ver_carta`, que devuelve el texto, la foto marcada y su bloque del registro. Las salidas van a `salidas/` con `ruta_salida`, y los modelos se cargan la primera vez que hacen falta, detrás de funciones pequeñas que los tests sustituyen.

Lo que el autor probó en local el 08/12 con GeoCLIP 1.3.0 (Python 3.12). `GeoCLIP().predict(ruta, top_k=3)` da 3 puntos y sus probabilidades. En CPU tarda 2 min 45 s por foto, y en Colab hay que pasar el modelo a `cuda`. El Panteón cayó a 0,6 km, Trevi a 2,2 km y el tranvía 28 en Alfama a 0,8 km. Dos pruebas no valen. La de la Puerta del Sol (0,4 km) era la foto del azulejo con el nombre escrito, que CLIP puede leer, y la del callejón de Trastevere (1.067 km, en Alemania) era una captura del mapa de OpenStreetMap, no una foto. Las dos se cambiaron el 08/12. La probabilidad del primero siempre sale entre 0,006 y 0,012, así que no sirve para saber si fiarse.

## Goals / Non-Goals

**Goals:**
- Que cada criterio de la Historia 3 tenga su test con modelos y servicios de mentira, sin GPU ni red.
- Que `unlost/donde.py` sea corto y se pueda explicar entero en la defensa (unas 80 líneas como objetivo).
- Que la posición salga siempre en local. La red solo pone el nombre y el fondo del mapa, igual que la voz con gTTS.

**Non-Goals:**
- Afinar GeoCLIP o cambiar su galería de puntos.
- Mezclar la foto con texto del OCR (carteles de calles) para afinar. Sería otra historia.
- Tocar el umbral del clasificador más allá de comprobar que sigue valiendo.

## Decisions

1. **Una pieza nueva, `unlost/donde.py`.** Tiene `puntos_geoclip(foto)` (el modelo), `duda(puntos)` (la regla), `nombre_del_punto(lat, lon, idioma)` (el nombre), `frase_del_sitio(...)` (lo que dice) y `pintar_mapa(puntos, salida)` (el mapa). Las junta `ver_donde(audio, foto, perfil, modelos, carpeta)` en `asistente.py`, al lado de `ver_carta` y como ella, porque necesita `ruta_salida` y así `donde.py` no depende del asistente. Devuelve el texto, la ruta del mapa y el bloque del registro. Los modelos y servicios llegan en un `ModelosDonde` para que los tests pasen unos de mentira.

2. **GeoCLIP se carga una vez y va a la GPU si la hay.** `GeoCLIP()` y `.to("cuda")` cuando `torch.cuda.is_available()`, con el import dentro de la función como Whisper y Qwen. `predict(foto, top_k=3)` devuelve tensores que se pasan a listas de `(lat, lon, prob)`.

3. **La duda sale de la distancia entre los 3 puntos (supuesto 3).** Se mide con la fórmula del haversine la distancia del primer punto a cada uno de los otros dos, y si la mayor pasa de `UMBRAL_DUDA_KM` Unlost duda. La probabilidad no sirve, porque es baja siempre (GeoCLIP reparte entre 100.000 puntos de su galería y por eso ninguno pasa de 0,012). Que los 3 puntos más probables caigan juntos dice que el modelo ve la misma zona desde distintos parecidos.
   - Opciones para el umbral. **10 km** dudaría en ciudades grandes cuando los puntos caen en barrios opuestos de la misma ciudad. **25 km (recomendada)** es el tamaño de un área metropolitana (Roma dentro del anillo GRA, Madrid dentro de la M-40), así que si los 3 caen dentro, la ciudad es fiable aunque la zona no tanto. **50 km** dejaría pasar puntos en dos ciudades cercanas (Madrid y Alcalá de Henares están a 30 km).
   - Se ajusta en Colab con las fotos de la demo mirando las distancias que quedan en el registro, como se ajustó el umbral del clasificador.

4. **Del punto al nombre, con Nominatim (supuesto 4).**
   - Opciones. **A. Nominatim (OpenStreetMap) a la inversa.** `GET https://nominatim.openstreetmap.org/reverse?lat=..&lon=..&format=jsonv2&zoom=14&accept-language=<idioma del perfil>` con `urllib`, como Frankfurter. Da la ciudad y el barrio en el idioma del perfil («Roma» para Lucía, «Rome» para Tom). Necesita red y pide un User-Agent propio y no más de una consulta por segundo. **B. `reverse_geocoder`.** Busca sin conexión la ciudad más cercana en GeoNames (las de más de 1.000 habitantes). Da la ciudad, pero no el barrio, y el nombre en inglés. **C. Preguntar a Qwen qué hay en esas coordenadas.** Se lo inventaría, y va contra el principio de que el LLM no decide.
   - **Elegida, A sola (decidido por el autor el 08/12).** Primero se propuso A con B de reserva, para decir al menos la ciudad sin red. El autor la quitó, porque la voz con gTTS también necesita internet y sin red Unlost no habla igualmente, así que la reserva no salvaba nada y costaba una dependencia y un camino de código más, cuando el profesor pidió código corto.
   - **Si Nominatim falla**, Unlost dice «Estás aquí.» («You're here.») con el mapa si lo hay, y el registro apunta por qué no hay nombre.
   - **«Cerca de» es el barrio, no el monumento.** Con `zoom=14` Nominatim da la ciudad (`city`, `town`, `village` o `municipality`) y la zona (`neighbourhood`, `quarter`, `suburb` o `city_district`, el primero que haya). Con un error de uno o dos km, nombrar el sitio más cercano al punto sonaría preciso y sería falso (el Panteón a 0,6 km podría salir como «cerca de Piazza Navona»). El barrio es lo que GeoCLIP sí acierta, que es el criterio 5.

5. **El mapa, un PNG con `staticmap` (supuesto 5).**
   - Opciones. **A. `staticmap` (recomendada).** Una imagen con el fondo de OpenStreetMap y los 3 puntos, el primero más grande y en rojo, en unas 10 líneas. Queda en `salidas/` como la foto de la carta y se ve igual en el cuaderno entregado. Necesita red para el fondo. **B. `folium`.** Mapa interactivo en el cuaderno, más vistoso, pero es HTML con JavaScript que se carga de internet al abrir el cuaderno, no deja imagen en `salidas/` y en la entrega puede verse en blanco. **C. matplotlib sin fondo.** Funciona sin red, pero unos puntos sobre ejes de latitud y longitud no dicen nada a escala de ciudad.
   - El encuadre lo calcula `staticmap` para que quepan los 3 puntos. Cuando Unlost duda sale un mapa de continente, y se ve por qué.
   - Si falla (sin red), no hay mapa, la voz sale igual y el registro apunta por qué.

6. **Las frases, fijas por idioma y sin nada por sitio.** «Estás en {ciudad}, cerca de {zona}.» y «You're in {ciudad}, near {zona}.», con «Estás en {ciudad}.» si no hay zona o es igual que la ciudad, y «Estás aquí.» si Nominatim no da nombre. La duda, «No estoy seguro de dónde estás. Hazle una foto a algo reconocible, como un monumento o un cartel con el nombre de la calle.», y sin foto, «Hazle una foto a lo que tienes delante y te digo dónde estás.», cada una con su versión en inglés. Son plantillas del idioma, no de cada sitio, así que cumplen el criterio 6.

7. **`album` pasa a `donde` en el clasificador.** Cambian `FUNCIONALIDADES`, la descripción en la pregunta al LLM («donde: quiere saber en qué sitio o en qué zona de la ciudad está a partir de lo que ve»), los dos ejemplos resueltos y los mensajes. Los ejemplos nuevos son frases distintas de las de la demo, «¿Sabes en qué parte de la ciudad estoy?» y «What neighbourhood is this?», y se deja «¿Dónde puedo cenar cerca del hotel?» como `ninguna`, que marca la frontera entre preguntar dónde estás y preguntar dónde ir. La comprobación de que los primeros tokens de las opciones son distintos ya existe y saltará en Colab si `donde` choca con otra.

8. **`atender` llama a `donde`.** Si la elección es `donde` y hay imagen, llama a `donde(...)` y la ruta del mapa va a `Respuesta.imagen_respuesta`. Si no hay imagen, pide la foto. El registro gana un bloque `donde` al lado de `carta`, con `puntos` (lat, lon y probabilidad), `distancia_max_km`, `duda`, `motivo`, `ciudad`, `zona`, `error_nombre`, `mapa` y `error_mapa`.

9. **La demo, en `ejemplos/donde.json`.** Cada ejemplo lleva su foto, su audio, el perfil y las coordenadas reales del sitio. Las coordenadas reales solo las usa el cuaderno para enseñar a cuántos km cayó el punto, nunca el código de Unlost, así que no son una tabla de sitios (criterio 6). El cuaderno enseña la foto, el mapa y los km, y cierra con los límites del criterio 5.

## Risks / Trade-offs

- [Un sitio genérico con los 3 puntos juntos y lejos de verdad (seguro y equivocado)] → la regla no lo caza. Se enseña en el cuaderno como límite si el Vicolo del Cedro sale así, y es la razón de pedir una foto de algo reconocible.
- [Las fotos famosas pueden estar en el entrenamiento de GeoCLIP y el acierto ser memoria] → se cuenta en el cuaderno (criterio 5), y la demo incluye fotos hechas por nosotros, no sacadas de internet.
- [Nominatim cambia el campo del barrio según el país (en Roma «Rione IX Pigna» o «Municipio Roma I»)] → se toma el primero de la lista de la decisión 4 y se ajusta el orden con las respuestas reales en Colab.
- [La política de Nominatim pide User-Agent propio y una consulta por segundo] → una consulta por petición, con un User-Agent genérico de la práctica, sin datos de nadie.
- [GeoCLIP, Whisper, Qwen y EasyOCR juntos no caben en la T4] → se comprueba en Colab. GeoCLIP usa el codificador de imagen de CLIP ViT-L/14, unos 1,7 GB en float32. Si no cabe, se pasa a float16 o se libera el OCR.
- [`geoclip` 1.3.0 o `staticmap` fijan versiones que chocan con las de Colab] → se instala en la celda de instalación y se comprueba en la primera ejecución.
- [Cambiar `album` por `donde` mueve las seguridades del clasificador] → se repiten los criterios 1 a 10 en Colab, y si «¿Dónde estoy?» queda por debajo de 0,7 se ajustan los ejemplos resueltos, no el umbral.

## Migration Plan

Se hace en la rama `f2-donde`, desde `main` con la carta ya unida, con los tests en verde en cada commit, y se une con un PR que revisa Nikolas. Los audios de `album` (`c10_diario_del_viaje.wav`) se borran cuando estén los nuevos.

## Supuestos (aceptados por el autor el 08/12)

1. **`donde` sustituye a `album`** en las opciones, los mensajes y el criterio 10, que pasa a «¿Dónde estoy?» (Lucía, `c10_donde_estoy.wav`), y se añade «Where am I?» (Tom, `c14_where_am_i.wav`). Los graba el autor.
2. **GeoCLIP 1.3.0 con `top_k=3`** y en la GPU de Colab (decisión 2).
3. **La duda, si alguno de los otros dos puntos está a más de 25 km del primero** (decisión 3). Se ajusta en Colab con las distancias del registro.
4. **El nombre, con Nominatim (ciudad y barrio en el idioma del perfil), sin reserva sin conexión** (decisión 4, cambiado por el autor el 08/12). Si falla, «Estás aquí.» con el mapa si lo hay. «Cerca de» nombra el barrio, nunca un monumento.
5. **El mapa, un PNG con `staticmap` y el fondo de OpenStreetMap** en `salidas/<audio>_<foto>.png`, y sin mapa si no hay red (decisión 5).
6. **Las frases, plantillas fijas por idioma** (español e inglés, los de los perfiles), sin nada por sitio (decisión 6).
7. **Sin foto no hay sitio.** Unlost pide la foto, como la carta.
8. **Las fotos de la demo** (cambiadas el 08/12) son cuatro de Wikimedia Commons con su autor y su licencia (Panteón, Trevi y Vicolo del Cedro con Lucía, tranvía 28 en Alfama con Tom) y dos nuestras que no están en internet (una azotea de Callao en Madrid y la ladera de Tâmpa en Brașov), con sus coordenadas reales en `ejemplos/donde.json` solo para enseñar los km en el cuaderno (decisión 9).
