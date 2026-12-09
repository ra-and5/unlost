"""El control de seguridad. Compara la bandeja de antes del escáner con la de
después y dice qué objetos siguen, cuáles faltan y cuáles hay que comprobar.
OWLv2 dice dónde hay objetos y DINOv2 da un vector de cada uno; aquí solo hay
cuentas con esos vectores, así que se prueba sin GPU."""

import json
import os
from dataclasses import dataclass

from unlost.owl import detectar, limpiar, solape
from unlost.vectores import mas_parecido, parecido, vector_clip_imagen, vector_clip_texto, vector_dino

# Los dos umbrales salen de la prueba de Colab del 09/12 con una bandeja de
# verdad. Lo que estaba dio de 0,48 a 0,98 y lo que faltaba de 0,18 a 0,27.
# Entre los dos queda una franja gris para no afirmar nada dudoso.
UMBRAL_ESTA = 0.45
UMBRAL_FALTA = 0.35
# Una caja metida más que esto en un objeto reconocido es un trozo suyo.
SOLAPE_TROZO = 0.3


@dataclass
class Objeto:
    nombre: str      # el que le pone CLIP, por ejemplo «a leather wallet»
    caja: tuple      # (x0, y0, x1, y1) en píxeles de su foto
    vector: list     # el de DINOv2, normalizado


def estado(p: float) -> str:
    """El color del objeto según lo que se parece a su pareja de después."""
    if p >= UMBRAL_ESTA:
        return "verde"
    if p < UMBRAL_FALTA:
        return "rojo"
    return "gris"


def primero_de(pareja: tuple) -> float:
    return pareja[0]


def emparejar(antes: list, despues: list) -> list:
    """El parecido de cada objeto de antes con su pareja de después, en el
    mismo orden que `antes`. Cada objeto de después solo puede ser pareja de
    uno de antes, para que si había dos móviles y vuelve uno, el otro falte
    (criterio 5). Se emparejan primero las parejas que más se parecen. Un
    objeto de antes que se queda sin pareja tiene parecido 0."""
    parejas = []
    for i in range(len(antes)):
        for j in range(len(despues)):
            parejas.append((parecido(antes[i].vector, despues[j].vector), i, j))
    parejas.sort(key=primero_de, reverse=True)

    resultado = [0.0] * len(antes)
    usados_antes = []
    usados_despues = []
    for p, i, j in parejas:
        if i in usados_antes or j in usados_despues:
            continue
        resultado[i] = p
        usados_antes.append(i)
        usados_despues.append(j)
    return resultado


def estados(antes: list, parecidos: list) -> list:
    """El estado de cada objeto de antes. Un objeto rojo cuya caja está
    metida más de `SOLAPE_TROZO` en la de uno verde (en la foto de antes) pasa
    a gris: seguramente es un trozo de ese objeto que OWLv2 no ha vuelto a
    cortar igual. En la prueba del 09/12 un trozo del llavero dio 0,26 con
    todo en la bandeja y estaba metido 0,32 en el mando; cuando faltaban las
    llaves de verdad, sus trozos tocaban como mucho 0,17 al cinturón. Si se
    equivoca, dice «compruébalo», nunca «lo tienes todo»."""
    colores = []
    for p in parecidos:
        colores.append(estado(p))

    resultado = []
    for i in range(len(antes)):
        color = colores[i]
        if color == "rojo":
            for j in range(len(antes)):
                if colores[j] == "verde" and solape(antes[i].caja, antes[j].caja) > SOLAPE_TROZO:
                    color = "gris"
        resultado.append(color)
    return resultado


def de_mas(antes: list, despues: list) -> list:
    """Los objetos de después que no estaban antes (criterio 6). Un objeto es
    nuevo si cumple las dos cosas:

    1. No se parece al menos `UMBRAL_FALTA` a ningún objeto de antes.
    2. No está metido (solape de más de `SOLAPE_TROZO`) en un objeto de
       después que sí se parece a uno de antes.

    Hacen falta las dos porque OWLv2 no corta igual las dos fotos y saca
    trozos sueltos. En la prueba del 09/12 un trozo del llavero se parecía
    0,40 a uno de antes (lo para la 1), y el borde de las llaves y la clavija
    de los auriculares no se parecían a nada pero estaban dentro de las llaves
    y de los auriculares (los para la 2)."""
    vectores_antes = []
    for objeto in antes:
        vectores_antes.append(objeto.vector)

    reconocidos = []
    sin_reconocer = []
    for objeto in despues:
        posicion, p = mas_parecido(objeto.vector, vectores_antes)
        if p >= UMBRAL_FALTA:
            reconocidos.append(objeto)
        else:
            sin_reconocer.append(objeto)

    resultado = []
    for objeto in sin_reconocer:
        es_un_trozo = False
        for reconocido in reconocidos:
            if solape(objeto.caja, reconocido.caja) > SOLAPE_TROZO:
                es_un_trozo = True
        if not es_un_trozo:
            resultado.append(objeto)
    return resultado


# Los nombres entre los que elige CLIP, con cómo se dicen en cada idioma.
# Son descriptivos porque con nombres cortos («keys», «a belt») CLIP confundía
# un trozo del llavero con el cinturón. «plural» sirve para decir «te falta»
# o «te faltan». No está el portátil: CLIP llamaba así al móvil y, además, un
# portátil ocupa más de un cuarto de la foto y `limpiar` lo quita.
NOMBRES = {
    "a smartphone": {"es": "el móvil", "en": "phone", "plural": False},
    "a leather wallet": {"es": "la cartera", "en": "wallet", "plural": False},
    "a bunch of keys": {"es": "las llaves", "en": "keys", "plural": True},
    "a car key fob": {"es": "el mando del coche", "en": "car key", "plural": False},
    "a wristwatch": {"es": "el reloj", "en": "watch", "plural": False},
    "a rolled-up belt": {"es": "el cinturón", "en": "belt", "plural": False},
    "white wired earphones": {"es": "los auriculares", "en": "earphones", "plural": True},
    "a phone charger": {"es": "el cargador", "en": "charger", "plural": False},
    "sunglasses": {"es": "las gafas de sol", "en": "sunglasses", "plural": True},
    "a passport": {"es": "el pasaporte", "en": "passport", "plural": False},
    "a water bottle": {"es": "la botella de agua", "en": "water bottle", "plural": False},
}

FRASES_CONTROL = {
    "es": {
        "antes": "Veo en tu bandeja {lista}.",
        "aviso_botella": "Ojo: en muchos aeropuertos los líquidos van en una bolsa "
                         "transparente y el portátil va aparte.",
        "todo": "Lo tienes todo.",
        "falta": "Te falta {lista}.",
        "faltan": "Te faltan {lista}.",
        "comprueba": "Comprueba {lista}.",
        "de_mas": "Hay algo que no estaba en tu bandeja ({lista}). Mira si es tuyo.",
        "nada": "No veo los objetos de la bandeja. Mírala otra vez.",
        "sin_foto": "Mira la bandeja para que la vea.",
        "y": "y",
        "tu": "",
    },
    "en": {
        "antes": "In your tray I can see {lista}.",
        "aviso_botella": "Heads up: at many airports liquids go in a clear bag "
                         "and laptops go separately.",
        "todo": "You've got everything.",
        "falta": "You're missing {lista}.",
        "faltan": "You're missing {lista}.",
        "comprueba": "Check {lista}.",
        "de_mas": "There's something that wasn't in your tray ({lista}). Check if it's yours.",
        "nada": "I can't see the things in the tray. Please look at it again.",
        "sin_foto": "Look at the tray so I can see it.",
        "y": "and",
        "tu": "your ",
    },
}


def decir_nombre(nombre: str, idioma: str) -> str:
    """«las llaves» en español y «your keys» en inglés."""
    return FRASES_CONTROL[idioma]["tu"] + NOMBRES[nombre][idioma]


def juntar(partes: list, idioma: str) -> str:
    """«a», «a y b», «a, b y c»."""
    if len(partes) == 1:
        return partes[0]
    principio = ", ".join(partes[:-1])
    return principio + " " + FRASES_CONTROL[idioma]["y"] + " " + partes[-1]


def sin_repetir(nombres: list) -> list:
    """Los nombres en el mismo orden pero una sola vez. El llavero salía en
    varias cajas y no hay que decir tres veces «las llaves»."""
    resultado = []
    for nombre in nombres:
        if nombre not in resultado:
            resultado.append(nombre)
    return resultado


def frase_antes(nombres: list, idioma: str) -> str:
    """Lo que dice Unlost al guardar la bandeja (criterios 1 y 2)."""
    frases = FRASES_CONTROL[idioma]
    if len(nombres) == 0:
        return frases["nada"]
    partes = []
    for nombre in sin_repetir(nombres):
        partes.append(decir_nombre(nombre, idioma))
    texto = frases["antes"].format(lista=juntar(partes, idioma))
    if "a water bottle" in nombres:
        texto = texto + " " + frases["aviso_botella"]
    return texto


def peor_estado(nombres: list, estados: list) -> dict:
    """El estado de cada nombre: el peor de sus objetos (rojo, luego gris,
    luego verde). Si había dos móviles y falta uno, «el móvil» sale rojo. Es
    mejor pedir que lo compruebe que decir que está todo."""
    orden = {"verde": 0, "gris": 1, "rojo": 2}
    resultado = {}
    for i in range(len(nombres)):
        nombre = nombres[i]
        if nombre not in resultado or orden[estados[i]] > orden[resultado[nombre]]:
            resultado[nombre] = estados[i]
    return resultado


def frase_despues(nombres: list, estados: list, de_mas: list, idioma: str) -> str:
    """Lo que dice Unlost al recoger la bandeja (criterios 3, 4, 6, 7 y 10).
    `nombres` y `estados` son los de los objetos de antes, en el mismo orden,
    y `de_mas` los nombres de lo que no estaba."""
    frases = FRASES_CONTROL[idioma]
    por_nombre = peor_estado(nombres, estados)
    faltan = []
    dudosos = []
    for nombre in sin_repetir(nombres):
        if por_nombre[nombre] == "rojo":
            faltan.append(nombre)
        elif por_nombre[nombre] == "gris":
            dudosos.append(nombre)

    partes = []
    if len(faltan) > 0:
        dichos = []
        for nombre in faltan:
            dichos.append(decir_nombre(nombre, idioma))
        if len(faltan) == 1 and not NOMBRES[faltan[0]]["plural"]:
            partes.append(frases["falta"].format(lista=juntar(dichos, idioma)))
        else:
            partes.append(frases["faltan"].format(lista=juntar(dichos, idioma)))
    if len(dudosos) > 0:
        dichos = []
        for nombre in dudosos:
            dichos.append(decir_nombre(nombre, idioma))
        partes.append(frases["comprueba"].format(lista=juntar(dichos, idioma)))
    if len(de_mas) > 0:
        dichos = []
        for nombre in sin_repetir(de_mas):
            dichos.append(NOMBRES[nombre][idioma])
        partes.append(frases["de_mas"].format(lista=juntar(dichos, idioma)))
    if len(partes) == 0:
        return frases["todo"]
    return " ".join(partes)


# La bandeja de antes se guarda en un archivo hasta que se recoge. Si existe,
# la siguiente foto es la de después (decisión 2).
ARCHIVO_BANDEJA = "bandeja.json"


def ruta_bandeja(carpeta: str) -> str:
    return os.path.join(carpeta, ARCHIVO_BANDEJA)


def guardar_bandeja(imagen: str, objetos: list, carpeta: str) -> None:
    """Guarda la foto de antes y cada objeto con su nombre, su caja y su
    vector. El vector se guarda para no tener que volver a pasar DINOv2 por
    la foto de antes al comparar."""
    lista = []
    for objeto in objetos:
        lista.append({"nombre": objeto.nombre, "caja": list(objeto.caja), "vector": objeto.vector})
    os.makedirs(carpeta, exist_ok=True)
    with open(ruta_bandeja(carpeta), "w", encoding="utf-8") as archivo:
        json.dump({"imagen": imagen, "objetos": lista}, archivo)


def leer_bandeja(carpeta: str):
    """(foto de antes, objetos) o None si no hay ninguna bandeja guardada."""
    if not os.path.exists(ruta_bandeja(carpeta)):
        return None
    with open(ruta_bandeja(carpeta), encoding="utf-8") as archivo:
        datos = json.load(archivo)
    objetos = []
    for o in datos["objetos"]:
        objetos.append(Objeto(o["nombre"], tuple(o["caja"]), o["vector"]))
    return datos["imagen"], objetos


def borrar_bandeja(carpeta: str) -> None:
    """Después de comparar se borra, para que la próxima foto sea otra vez
    la de antes de otro control."""
    if os.path.exists(ruta_bandeja(carpeta)):
        os.remove(ruta_bandeja(carpeta))


# Lo que se le pide a OWLv2. Son textos cortos porque solo tiene que decir
# dónde hay algo; el nombre bueno lo pone CLIP con NOMBRES. Es la lista de la
# prueba de Colab del 09/12, que encontró todos los objetos de la bandeja.
BUSCAR = ["a phone", "a wallet", "keys", "a watch", "a belt", "headphones", "earphones",
          "a charger", "sunglasses", "a passport", "coins", "a water bottle"]

_vectores_nombres = None  # los de CLIP de cada nombre, se calculan una vez


def enderezar(foto: str, salida: str) -> str:
    """Guarda la foto derecha en `salida` y devuelve la ruta. El móvil guarda
    el giro aparte (EXIF) y sin esto las cajas no coinciden con la foto."""
    from PIL import Image, ImageOps

    imagen = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    imagen.save(salida)
    return salida


def objetos_de_la_foto(foto: str) -> list:
    """Los objetos de una foto ya derecha: OWLv2 dice dónde, CLIP pone el
    nombre y DINOv2 da el vector."""
    global _vectores_nombres
    from PIL import Image

    if _vectores_nombres is None:
        _vectores_nombres = []
        for nombre in NOMBRES:
            _vectores_nombres.append(vector_clip_texto("a photo of " + nombre))
    nombres = list(NOMBRES)

    imagen = Image.open(foto).convert("RGB")
    detecciones = limpiar(detectar(imagen, BUSCAR), imagen.width, imagen.height)
    objetos = []
    for deteccion in detecciones:
        recorte = imagen.crop(deteccion.caja)
        posicion, p = mas_parecido(vector_clip_imagen(recorte), _vectores_nombres)
        objetos.append(Objeto(nombres[posicion], deteccion.caja, vector_dino(recorte)))
    return objetos
