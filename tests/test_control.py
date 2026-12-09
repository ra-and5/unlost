"""La lógica del control con vectores de mentira, sin OWLv2 ni DINOv2. Los
números de cada criterio son los de la historia."""

from unlost.control import UMBRAL_ESTA, UMBRAL_FALTA, Objeto, emparejar, estado

# Vectores de longitud 1 fáciles de seguir: dos iguales se parecen 1 y dos
# perpendiculares se parecen 0.
MOVIL = [1.0, 0.0, 0.0]
CARTERA = [0.0, 1.0, 0.0]
LLAVES = [0.0, 0.0, 1.0]


def objeto(nombre, vector):
    return Objeto(nombre, (0, 0, 10, 10), vector)


def test_los_umbrales_dejan_una_franja_gris_en_medio():
    assert UMBRAL_FALTA < UMBRAL_ESTA


def test_estado_verde_rojo_y_gris():
    assert estado(0.94) == "verde"
    assert estado(0.18) == "rojo"
    assert estado(0.40) == "gris"


def test_criterio_3_todo_esta():
    antes = [objeto("a smartphone", MOVIL), objeto("a leather wallet", CARTERA)]
    despues = [objeto("a leather wallet", CARTERA), objeto("a smartphone", MOVIL)]
    parecidos = emparejar(antes, despues)
    assert parecidos == [1.0, 1.0]
    assert [estado(p) for p in parecidos] == ["verde", "verde"]


def test_criterio_4_falta_la_cartera():
    antes = [objeto("a smartphone", MOVIL), objeto("a leather wallet", CARTERA)]
    despues = [objeto("a smartphone", MOVIL)]
    assert [estado(p) for p in emparejar(antes, despues)] == ["verde", "rojo"]


def test_criterio_5_dos_moviles_y_vuelve_uno():
    # El segundo móvil se parece mucho al primero, pero el único móvil de
    # después ya es pareja del primero y no se puede usar dos veces.
    otro_movil = [0.95, 0.31, 0.0]
    antes = [objeto("a smartphone", MOVIL), objeto("a smartphone", otro_movil)]
    despues = [objeto("a smartphone", MOVIL)]
    assert [estado(p) for p in emparejar(antes, despues)] == ["verde", "rojo"]


def test_criterio_7_un_parecido_entre_los_umbrales_sale_gris():
    dudoso = [0.917, 0.0, 0.4]  # se parece 0,4 a unas llaves
    antes = [objeto("a bunch of keys", LLAVES)]
    despues = [objeto("a bunch of keys", dudoso)]
    assert [estado(p) for p in emparejar(antes, despues)] == ["gris"]


def test_sin_nada_despues_falta_todo():
    antes = [objeto("a smartphone", MOVIL), objeto("a bunch of keys", LLAVES)]
    assert emparejar(antes, []) == [0.0, 0.0]
