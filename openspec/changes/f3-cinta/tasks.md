# Tasks

Cada tarea que añade un archivo a `unlost/` lo añade también a `ORDEN` en `scripts/exportar_notebook.py` y regenera el notebook.

## 0. Prueba de los supuestos (la marca el autor)

- [ ] 0.1 Vídeo de 10 a 15 s con 4 o 5 maletas y foto de la tuya, y prueba en Colab de OWLv2, CLIP (texto y foto) y DINOv2. Hecho cuando las puntuaciones de la tuya y de las demás y el tiempo por fotograma están apuntados y se han elegido los umbrales (supuestos 1 a 5).

## 1. Perfil

- [ ] 1.1 `foto_maleta` y `maleta` en `Perfil`, opcionales, y en Lucía y Tom (decisión 10). Hecho cuando `tests/test_perfil.py` pasa con los dos perfiles y con uno sin maleta.

## 2. Lógica de la cinta

- [ ] 2.1 `unlost/cinta.py` con el estado de cada maleta a partir de su parecido y los dos umbrales (decisiones 4 y 5). Hecho cuando `tests/test_cinta.py` pasa con los criterios 3 y 4 con parecidos de mentira.
- [ ] 2.2 La regla de varios fotogramas seguidos y el segundo en que aparece (decisión 6). Hecho cuando `tests/test_cinta.py` pasa con los criterios 1, 2 y 5.
- [ ] 2.3 Las frases en `es` y `en` y los casos sin vídeo y sin maleta en el perfil (decisión 7). Hecho cuando `tests/test_cinta.py` pasa con los criterios 6 y 7 y el 3 en inglés.
- [ ] 2.4 Leer los fotogramas del vídeo y CLIP detrás de funciones pequeñas (decisiones 1 a 4). Hecho cuando los tests siguen en verde sin torch, transformers ni OpenCV.

## 3. Asistente

- [ ] 3.1 `ver_cinta` y la llamada desde `atender`, con el bloque `cinta` en el registro (decisión 9). Hecho cuando `tests/test_asistente.py` pasa con el criterio 8 y con «cinta» sin vídeo.
- [ ] 3.2 El vídeo marcado y el mejor fotograma en `salidas/` (decisión 8). Hecho cuando `tests/test_asistente.py` comprueba que se guardan con el nombre del audio.

## 4. Demo

- [ ] 4.1 Ejemplos de la cinta en `ejemplos/ejemplos.json` con su vídeo y el notebook regenerado. Hecho cuando `tests/test_exportar.py` pasa.
- [ ] 4.2 Vídeos, foto de la maleta y audios de la demo (lo hace el autor).
- [ ] 4.3 Ejecutar el notebook en Colab y comprobar los criterios con vídeos de verdad (lo hace el autor). Apuntar el resultado en `docs/decisiones.md`.
