"""El control de seguridad: OWLv2, CLIP y DINOv2 miran la bandeja antes y
después del escáner, y el código decide qué falta."""

import json
from pathlib import Path

from partes.comun import NOMBRES, ancla, celda_codigo, celda_markdown, llamada_ver_ejemplo, nombre_en_ejemplos

TITULO = "El control de seguridad"
ANCLA = "control"
ANEXO = "D"
PAQUETES = []
GPU = True

# Sus audios y fotos, en la carpeta de su cuaderno. El JSON se queda en ejemplos/.
CARPETA = "4-control"
CONTROL = Path("ejemplos") / "control.json"

# Cada «después» se compara con el «antes» anterior, así que van por parejas.
# La primera (sin las llaves) va en la parte principal y la segunda (con todo), en el anexo.
PAREJA_PRINCIPAL = 0

PROBLEMAS = (
    "#### Problemas y cómo los resolvimos\n\n"
    "1. **El YOLO de la asignatura no conoce una cartera, unas llaves ni un cargador.** OWLv2 busca los "
    "objetos por su nombre en inglés.\n"
    "2. **OWLv2 se equivoca de nombre.** Llamó «headphones» al cinturón, así que el nombre lo pone CLIP.\n"
    "3. **Comparar con OWLv2 no servía.** Daba casi 1 a las llaves también cuando no estaban, y CLIP "
    "separaba peor que DINOv2 (0,75 frente a 0,81). Por eso se compara con DINOv2.\n\n"
    "**Límites.** Un objeto puede salir en varias cajas, lo que OWLv2 no ve antes no se puede comprobar "
    "después, y los umbrales salen de una sola bandeja."
)

CONTROL_INTRO = (
    "## Control de seguridad\n\n"
    "El viajero mira la bandeja al dejarla en el escáner y otra vez al recogerla. OWLv2 dice dónde hay "
    "objetos, CLIP pone nombre a cada uno y DINOv2 da un vector de cada recorte. La primera foto se guarda "
    "en `salidas/bandeja.json`. Con la segunda, cada objeto de antes se empareja con uno de después (sin "
    "repetir) y sale verde si se parece 0,45 o más, rojo si se parece menos de 0,35 y gris en medio. La "
    "foto marcada es la de antes, para que se vea en rojo lo que falta.\n\n"
    "Las fotos se hacen en este orden porque cada una de antes guarda la bandeja y la siguiente la compara. "
    "La celda siguiente borra la bandeja que quedara de otra ejecución."
)
CONTROL_LIMITES = (
    "### Límites del control\n\n"
    "**Lo que salió en Colab (T4), 09/12.** Las cuatro fotos dieron lo esperado. Con todo en la bandeja el "
    "parecido fue de 0,51 a 0,93 y Unlost dijo «Lo tienes todo». Sin las llaves, las llaves y los dos trozos "
    "del mando dieron 0, el resto de 0,90 a 0,98, y dijo «Te faltan las llaves y el mando del coche». En "
    "local había salido casi igual (0,52 a 0,93).\n\n"
    "**Un objeto sale en varias cajas.** El llavero salió en tres (llaves y dos trozos del mando). Por voz "
    "se dice una vez cada nombre, pero en la foto se ven todas. Si un trozo no se vuelve a encontrar y está "
    "pegado a un objeto que sí, sale gris y no rojo. Con estas fotos reducidas a 1.600 px pasa con un trozo "
    "del mando (0,26), y Unlost dice «Comprueba el mando del coche» en vez de «Lo tienes todo».\n\n"
    "**Lo que OWLv2 no ve antes no se puede comprobar después.** Y un portátil no se detecta: ocupa más de "
    "un cuarto de la foto y se descarta como si fuera la bandeja.\n\n"
    "**De dos objetos iguales no se sabe cuál ha vuelto.** Si falta uno, se dice que falta, pero el rojo "
    "puede salir en el otro.\n\n"
    "**Los umbrales salen de una sola bandeja.** El mínimo de lo que estaba fue 0,46 y el umbral es 0,45, "
    "así que con otras fotos puede salir gris algo que está."
)


def fotos(raiz: Path) -> list[dict]:
    return json.loads((raiz / CONTROL).read_text(encoding="utf-8"))


def parejas(raiz: Path) -> list[list[dict]]:
    todas = fotos(raiz)
    return [todas[i:i + 2] for i in range(0, len(todas), 2)]


def archivos(raiz: Path) -> list[str]:
    return [nombre_en_ejemplos(e[campo]) for e in fotos(raiz) for campo in ("audio", "imagen")]


def celdas_de_la_pareja(pareja: list[dict]) -> list[dict]:
    # Se borra la bandeja que quedara de otra ejecución, para que el «antes» sea el de esta pareja.
    celdas = [celda_codigo("borrar_bandeja(CARPETA_SALIDAS)")]
    for ejemplo in pareja:
        celdas.append(celda_markdown(
            f"#### Criterio {ejemplo['criterio']} · {ejemplo['momento']} · {NOMBRES[ejemplo['perfil']]}\n\n"
            f"Se espera: {ejemplo['se_espera']}."))
        celdas.append(celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "control", ejemplo["imagen"])))
    return celdas


def principal(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(ancla(ANCLA) + CONTROL_INTRO)]
    celdas += celdas_de_la_pareja(parejas(raiz)[PAREJA_PRINCIPAL])
    celdas.append(celda_markdown(
        PROBLEMAS + f"\n\n[→ Anexo {ANEXO}. El control a fondo](#anexo-{ANEXO.lower()}), con la bandeja en la que "
        "está todo y los límites con sus números"))
    return celdas


def a_fondo(raiz: Path) -> list[dict]:
    celdas = [celda_markdown(
        ancla(f"anexo-{ANEXO.lower()}") + f"## Anexo {ANEXO}. El control a fondo\n\n[↩ volver al control](#{ANCLA})\n\n"
        "### Con todo en la bandeja")]
    for numero, pareja in enumerate(parejas(raiz)):
        if numero != PAREJA_PRINCIPAL:
            celdas += celdas_de_la_pareja(pareja)
    celdas.append(celda_markdown(CONTROL_LIMITES))
    return celdas
