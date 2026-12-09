"""El control de seguridad. Compara la bandeja de antes del escáner con la de
después y dice qué objetos siguen, cuáles faltan y cuáles hay que comprobar.
OWLv2 dice dónde hay objetos y DINOv2 da un vector de cada uno; aquí solo hay
cuentas con esos vectores, así que se prueba sin GPU."""

from dataclasses import dataclass

from unlost.owl import solape
from unlost.vectores import mas_parecido, parecido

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
