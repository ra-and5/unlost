"""¿Dónde estoy?: GeoCLIP da 3 puntos de la foto y el código decide si duda."""

import json
from pathlib import Path

from partes.comun import (NOMBRES, celda_codigo, celda_markdown, enlace, enlace_evidencia, imagen,
                          llamada_ver_ejemplo, nombre_en_ejemplos)

TITULO = "¿Dónde estoy?"
ANCLA = "donde"
ANEXO = "C"
PAQUETES = ["geoclip==1.3.0", "staticmap==0.5.7"]
GPU = True

# Sus audios y fotos, en la carpeta de su cuaderno. El JSON se queda en ejemplos/.
CARPETA = "3-donde"
DONDE = Path("ejemplos") / "donde.json"

# La parte principal: el Panteón (famoso), una foto nuestra que acierta, otra que falla sin dudar y el mismo
# sitio con una foto y con las dos mitades de un giro en vídeo, para ver cuándo aporta algo el vídeo.
# Las demás van al anexo.
PRINCIPALES = ["ejemplos/3-donde/donde_panteon.jpg", "ejemplos/3-donde/donde_mia_2.jpg", "ejemplos/3-donde/donde_mia_1.jpg",
               "ejemplos/3-donde/donde_castillo.jpg", "ejemplos/3-donde/donde_castillo_1.mp4",
               "ejemplos/3-donde/donde_castillo_2.mp4"]

PROBLEMAS = (
    "#### Problemas y cómo los resolvimos\n\n"
    "1. **La probabilidad de GeoCLIP no sirve para dudar.** Sale muy baja, de 0,006 a 0,038, porque la "
    "reparte entre 100.000 puntos. Por eso la duda sale de la distancia entre sus 3 puntos.\n"
    "2. **Las fotos famosas pueden estar en su entrenamiento.** Acertarlas puede ser memoria, así que "
    "junto al Panteón van fotos y un vídeo nuestros, que no están en internet.\n"
    "3. **Nombrar el monumento más cercano sonaría preciso y sería falso.** GeoCLIP se equivoca en uno o dos "
    "km, así que Unlost dice el barrio.\n\n"
    "**Límite.** Con Brașov los 3 puntos cayeron juntos en Italia, y Unlost dijo un sitio equivocado sin "
    "dudar. La regla de los 25 km no puede cazar un error seguro."
)

DONDE_INTRO = (
    "## ¿Dónde estoy?\n\n"
    "El viajero hace una foto de lo que tiene delante y pregunta dónde está, sin GPS. GeoCLIP da los 3 puntos "
    "más probables. Si alguno cae a más de 25 km del primero, Unlost duda y pide otra foto. Si no, Nominatim "
    "(OpenStreetMap) da la ciudad y el barrio del primero, y la tarjeta enseña el mapa con los 3 puntos.\n\n"
    f"El castillo de San Fernando (Alicante) sale con una foto y con las dos mitades de un giro en vídeo, para "
    f"ver cuándo ayuda el vídeo ({enlace(f'cómo lee un vídeo, en el anexo {ANEXO}', f'anexo-{ANEXO.lower()}')}). Las "
    "coordenadas reales solo las usa este cuaderno, para decir a cuántos km cae el punto. Unlost no las conoce."
)
REGLA_VIDEO = (
    "### Cómo lee un vídeo\n\n"
    "Si en vez de una foto llega un vídeo corto, Unlost saca un fotograma por segundo (como mucho 10, "
    "repartidos por todo el vídeo), GeoCLIP da el punto de cada uno y el centro es el punto con más "
    "fotogramas a 25 km o menos. Si coinciden más de la mitad, dice la zona del centro. Si no, duda. El mapa "
    "enseña un punto por fotograma. El giro del castillo va cortado en dos mitades, la primera con pinos y "
    "cielo y la segunda con la ciudad y el mar."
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


def celdas_de_la_foto(ejemplo: dict, linea: str = "") -> list[dict]:
    if ejemplo["credito"]:
        credito = f"Foto de {ejemplo['credito']}."
    elif ejemplo["imagen"].endswith(".mp4"):
        credito = "Vídeo nuestro, que no está en internet."
    else:
        credito = "Foto nuestra, que no está en internet."
    return [
        celda_markdown(f"#### Criterio {ejemplo['criterio']} · {ejemplo['sitio']} · {NOMBRES[ejemplo['perfil']]}\n\n{credito}"
                       + (f" {linea}" if linea else "")),
        celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "donde", ejemplo["imagen"], real=ejemplo["real"],
                                         sitio=ejemplo["sitio"])),
    ]


def principal(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(DONDE_INTRO, id=ANCLA)]
    por_foto = {e["imagen"]: e for e in fotos(raiz)}
    for imagen in PRINCIPALES:
        celdas += celdas_de_la_foto(por_foto[imagen])
    celdas.append(celda_markdown(
        PROBLEMAS + "\n\n" + enlace(f"→ Anexo {ANEXO}. ¿Dónde estoy? a fondo", f"anexo-{ANEXO.lower()}")
        + ", con las fotos de Roma y Lisboa y todos los límites"))
    return celdas


def a_fondo(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(
        f"## Anexo {ANEXO}. ¿Dónde estoy? a fondo\n\n" + enlace("↩ volver a ¿dónde estoy?", ANCLA) + "\n\n"
        + REGLA_VIDEO + "\n\n### Las demás fotos\n\nFotos de Wikimedia Commons, con su autor y su licencia.",
        id=f"anexo-{ANEXO.lower()}")]
    for ejemplo in fotos(raiz):
        if ejemplo["imagen"] not in PRINCIPALES:
            celdas += celdas_de_la_foto(ejemplo)
    celdas.append(celda_markdown(DONDE_LIMITES))
    return celdas


# El cuaderno de entrega, con el formato del de la asignatura

CAPTURA = Path("docs") / "entrega" / "donde_video_mitad1.jpg"

INTRO_ENTREGA = (
    "## 8. Localización (GeoCLIP)\n"
    "\n"
    "GeoCLIP devuelve los 3 puntos más probables de la foto. Si alguno cae a más de 25 km del primero, "
    "Unlost duda y pide otra foto. Si no, Nominatim traduce el punto a ciudad y barrio. Con un vídeo, "
    "analiza un fotograma por segundo."
)

COMO_LLEGAMOS_ENTREGA = (
    "### Alternativas evaluadas\n"
    "\n"
    "{captura}\n"
    "\n"
    "- La probabilidad de GeoCLIP no sirve para decidir cuándo dudar (es muy baja, de 0,006 a 0,038), así"
    " que la duda se basa en la distancia entre sus 3 puntos.\n"
    "- Las fotos famosas pueden estar en su entrenamiento, así que probamos también fotos y un vídeo "
    "nuestros. En la primera mitad del vídeo, ningún fotograma cae en Alicante.\n"
    "- Ejecución completa: {evidencia}"
)

METRICAS_ENTREGA = (
    "Acierta en 3 de 6: el Panteón (0,6 km), Callao (0,2 km) y el castillo (1,0 km). En los dos vídeos "
    "duda. En Brașov falla sin dudar, a 1.256 km. Cuando da una ubicación, acierta 3 de 4. No hay matriz "
    "de confusión porque no hay clases, sino distancias."
)


def entrega(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(INTRO_ENTREGA, id=ANCLA)]
    por_foto = {e["imagen"]: e for e in fotos(raiz)}
    for imagen_ in PRINCIPALES:
        ejemplo = por_foto[imagen_]
        celdas.append(celda_codigo(
            llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "donde", ejemplo["imagen"], real=ejemplo["real"],
                                sitio=ejemplo["sitio"]),
            titulo=ejemplo["sitio"]))
    celdas.append(celda_markdown(COMO_LLEGAMOS_ENTREGA.format(
        captura=imagen(raiz / CAPTURA, "Los fotogramas de la primera mitad del vídeo"), evidencia=enlace_evidencia(CARPETA))))
    celdas.append(celda_markdown("### Métricas"))
    celdas.append(celda_codigo(f"ver_distancias({CARPETA!r})", titulo="Error en km: acierta, duda o falla"))
    celdas.append(celda_markdown(METRICAS_ENTREGA))
    return celdas
