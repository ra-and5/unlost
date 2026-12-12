"""¿Dónde estoy?: GeoCLIP da 3 puntos de la foto y el código decide si duda."""

import json
from pathlib import Path

from partes.comun import NOMBRES, ancla, celda_codigo, celda_markdown, llamada_ver_ejemplo, nombre_en_ejemplos

TITULO = "¿Dónde estoy?"
ANCLA = "donde"
ANEXO = "C"
PAQUETES = ["geoclip==1.3.0", "staticmap==0.5.7"]
GPU = True

# Sus audios y fotos, en la carpeta de su cuaderno. El JSON se queda en ejemplos/.
CARPETA = "3-donde"
DONDE = Path("ejemplos") / "donde.json"

# La parte principal, todo nuestro: una foto que acierta, otra que falla y el mismo sitio con una foto y con
# las dos mitades de un giro en vídeo, para ver cuándo aporta algo el vídeo. Las demás van al anexo.
PRINCIPALES = ["ejemplos/3-donde/donde_mia_2.jpg", "ejemplos/3-donde/donde_mia_1.jpg",
               "ejemplos/3-donde/donde_castillo.jpg", "ejemplos/3-donde/donde_castillo_1.mp4",
               "ejemplos/3-donde/donde_castillo_2.mp4"]

PROBLEMAS = (
    "#### Problemas y cómo los resolvimos\n\n"
    "1. **La probabilidad de GeoCLIP no sirve para dudar.** Sale siempre entre 0,006 y 0,012, porque la "
    "reparte entre 100.000 puntos. Por eso la duda sale de la distancia entre sus 3 puntos.\n"
    "2. **Las fotos famosas pueden estar en su entrenamiento.** Acertarlas puede ser memoria, así que "
    "probamos también fotos y un vídeo nuestros, que no están en internet. Son los de aquí arriba.\n"
    "3. **Nombrar el monumento más cercano sonaría preciso y sería falso.** GeoCLIP se equivoca en uno o dos "
    "km, así que Unlost dice el barrio.\n\n"
    "**Límite.** Con Brașov los 3 puntos cayeron juntos en Italia, y Unlost dijo un sitio equivocado sin "
    "dudar. La regla de los 25 km no puede cazar un error seguro."
)

DONDE_INTRO = (
    "## ¿Dónde estoy?\n\n"
    "El viajero hace una foto de lo que tiene delante y pregunta dónde está, sin GPS. GeoCLIP da los 3 "
    "puntos más probables de la foto. Si alguno de los otros dos cae a más de 25 km del primero, Unlost "
    "duda y pide una foto de algo reconocible. Si no, Nominatim (OpenStreetMap) pone nombre al primer "
    "punto, la ciudad y el barrio en el idioma del perfil, y el mapa con los 3 puntos queda en `salidas/`. "
    "La probabilidad de GeoCLIP no sirve para dudar, porque sale baja siempre (de 0,006 a 0,012).\n\n"
    "**Con vídeo.** Si en vez de una foto llega un vídeo corto, Unlost saca un fotograma por segundo (como "
    "mucho 10, repartidos por todo el vídeo), GeoCLIP da el punto de cada uno y el centro es el punto con más "
    "fotogramas a 25 km o menos. Si coinciden más de la mitad, dice la zona del centro. Si no, duda. El mapa "
    "enseña un punto por fotograma. El castillo de San Fernando (Alicante) sale tres veces: una foto y el "
    "mismo giro de vídeo cortado en dos mitades, la primera con pinos y cielo y la segunda con la ciudad y el "
    "mar. Así se ve cuándo ayuda el vídeo y cuándo no.\n\n"
    "Las coordenadas reales de cada foto solo las usa este cuaderno, para decir a cuántos km cae el punto. "
    "Unlost no las conoce."
)
DONDE_LIMITES = (
    "### Límites de ¿Dónde estoy?\n\n"
    "**Lo que salió en Colab (T4), 08/12.** Panteón a 0,6 km, Trevi a 2,2 km, Alfama a 0,8 km, Callao (foto "
    "nuestra) a 0,2 km y el Vicolo del Cedro a 0,3 km. Brașov (foto nuestra) cayó en Lecco, en Italia, a "
    "1.256 km. La duda no saltó en ninguna foto.\n\n"
    "**Acierta la zona, no la calle.** GeoCLIP elige entre 100.000 puntos de su galería y se equivoca "
    "en uno o dos km aunque acierte, así que Unlost dice el barrio y nunca el monumento más cercano.\n\n"
    "**Los 3 puntos salen siempre juntos, también cuando se equivoca.** En las seis fotos los 3 mejores "
    "puntos de GeoCLIP cayeron cerca unos de otros, y Unlost no dudó en ninguna. Con Brașov cayeron a "
    "0,5 km entre sí, en Lecco, con la probabilidad más alta de todas (0,038), y Unlost dijo un sitio "
    "equivocado sin dudar. La regla de los 25 km no puede cazar un error seguro.\n\n"
    "**Con un sitio genérico puede perderse.** Una calle sin nada propio se parece a muchas otras. El "
    "Vicolo del Cedro lo acertó a 0,3 km, pero Brașov, una vista de una ciudad sin nada famoso, la "
    "mandó a otro país.\n\n"
    "**Las fotos famosas pueden estar en su entrenamiento.** GeoCLIP aprendió con millones de fotos de "
    "internet con su posición, y las del Panteón, Trevi o el tranvía 28 son de Wikimedia Commons. "
    "Acertarlas puede ser memoria. Por eso hay dos fotos nuestras, la de Callao y la de Brașov, que no "
    "están en internet y GeoCLIP no ha podido ver al entrenarse. Acertó una y falló la otra.\n\n"
    "**Un país sin ciudad.** El punto de Trevi cayó dentro del Vaticano, que es un país sin ciudad, y "
    "Nominatim solo dio el país y el barrio. Unlost decía «Estás aquí». Desde el 08/12 dice el país, "
    "«Estás en Ciudad del Vaticano»."
)


def fotos(raiz: Path) -> list[dict]:
    return json.loads((raiz / DONDE).read_text(encoding="utf-8"))


def archivos(raiz: Path) -> list[str]:
    return [nombre_en_ejemplos(e[campo]) for e in fotos(raiz) for campo in ("audio", "imagen")]


def celdas_de_la_foto(ejemplo: dict) -> list[dict]:
    if ejemplo["credito"]:
        credito = f"Foto de {ejemplo['credito']}."
    elif ejemplo["imagen"].endswith(".mp4"):
        credito = "Vídeo nuestro, que no está en internet."
    else:
        credito = "Foto nuestra, que no está en internet."
    return [
        celda_markdown(f"#### Criterio {ejemplo['criterio']} · {ejemplo['sitio']} · {NOMBRES[ejemplo['perfil']]}\n\n{credito}"),
        celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "donde", ejemplo["imagen"], real=ejemplo["real"])),
    ]


def principal(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(ancla(ANCLA) + DONDE_INTRO)]
    por_foto = {e["imagen"]: e for e in fotos(raiz)}
    for imagen in PRINCIPALES:
        celdas += celdas_de_la_foto(por_foto[imagen])
    celdas.append(celda_markdown(
        PROBLEMAS + f"\n\n[→ Anexo {ANEXO}. ¿Dónde estoy? a fondo](#anexo-{ANEXO.lower()}), con las fotos de "
        "Roma y Lisboa y todos los límites"))
    return celdas


def a_fondo(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(
        ancla(f"anexo-{ANEXO.lower()}") + f"## Anexo {ANEXO}. ¿Dónde estoy? a fondo\n\n[↩ volver a ¿dónde estoy?](#{ANCLA})\n\n"
        "### Las demás fotos\n\nFotos de Wikimedia Commons, con su autor y su licencia.")]
    for ejemplo in fotos(raiz):
        if ejemplo["imagen"] not in PRINCIPALES:
            celdas += celdas_de_la_foto(ejemplo)
    celdas.append(celda_markdown(DONDE_LIMITES))
    return celdas
