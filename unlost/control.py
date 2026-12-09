"""El control de seguridad. Compara la bandeja de antes del escáner con la de
después y dice qué objetos siguen, cuáles faltan y cuáles hay que comprobar.
OWLv2 dice dónde hay objetos y DINOv2 da un vector de cada uno; aquí solo hay
cuentas con esos vectores, así que se prueba sin GPU."""

from dataclasses import dataclass

from unlost.vectores import parecido

# Los dos umbrales salen de la prueba de Colab del 09/12 con una bandeja de
# verdad. Lo que estaba dio de 0,48 a 0,98 y lo que faltaba de 0,18 a 0,27.
# Entre los dos queda una franja gris para no afirmar nada dudoso.
UMBRAL_ESTA = 0.45
UMBRAL_FALTA = 0.35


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
