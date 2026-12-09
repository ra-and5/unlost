"""La lógica del control con vectores de mentira, sin OWLv2 ni DINOv2. Los
números de cada criterio son los de la historia."""

from unlost.control import UMBRAL_ESTA, UMBRAL_FALTA, Objeto, de_mas, emparejar, estado

# Vectores de longitud 1 fáciles de seguir: dos iguales se parecen 1 y dos
# perpendiculares se parecen 0.
MOVIL = [1.0, 0.0, 0.0, 0.0]
CARTERA = [0.0, 1.0, 0.0, 0.0]
LLAVES = [0.0, 0.0, 1.0, 0.0]
GAFAS = [0.0, 0.0, 0.0, 1.0]


def objeto(nombre, vector, caja=(0, 0, 10, 10)):
    return Objeto(nombre, caja, vector)


def colores(antes, despues):
    """El estado de cada objeto de antes, para leer los tests más fácil."""
    resultado = []
    for p in emparejar(antes, despues):
        resultado.append(estado(p))
    return resultado


def test_los_umbrales_dejan_una_franja_gris_en_medio():
    assert UMBRAL_FALTA < UMBRAL_ESTA


def test_estado_verde_rojo_y_gris():
    assert estado(0.94) == "verde"
    assert estado(0.18) == "rojo"
    assert estado(0.40) == "gris"


def test_emparejar_da_el_parecido_de_cada_objeto_en_su_orden():
    antes = [objeto("a smartphone", MOVIL), objeto("a leather wallet", CARTERA)]
    despues = [objeto("a leather wallet", CARTERA), objeto("a smartphone", MOVIL)]
    assert emparejar(antes, despues) == [1.0, 1.0]


def test_criterio_3_todo_esta():
    antes = [objeto("a smartphone", MOVIL), objeto("a leather wallet", CARTERA)]
    despues = [objeto("a leather wallet", CARTERA), objeto("a smartphone", MOVIL)]
    assert colores(antes, despues) == ["verde", "verde"]


def test_criterio_4_falta_la_cartera():
    antes = [objeto("a smartphone", MOVIL), objeto("a leather wallet", CARTERA)]
    despues = [objeto("a smartphone", MOVIL)]
    assert colores(antes, despues) == ["verde", "rojo"]


def test_criterio_5_dos_moviles_y_vuelve_uno():
    # El segundo móvil se parece mucho al primero, pero el único móvil de
    # después ya es pareja del primero y no se puede usar dos veces.
    otro_movil = [0.95, 0.31, 0.0, 0.0]
    antes = [objeto("a smartphone", MOVIL), objeto("a smartphone", otro_movil)]
    despues = [objeto("a smartphone", MOVIL)]
    assert colores(antes, despues) == ["verde", "rojo"]


def test_criterio_7_un_parecido_entre_los_umbrales_sale_gris():
    dudoso = [0.917, 0.0, 0.4, 0.0]  # se parece 0,4 a unas llaves
    antes = [objeto("a bunch of keys", LLAVES)]
    despues = [objeto("a bunch of keys", dudoso)]
    assert colores(antes, despues) == ["gris"]


def test_sin_nada_despues_falta_todo():
    antes = [objeto("a smartphone", MOVIL), objeto("a bunch of keys", LLAVES)]
    assert emparejar(antes, []) == [0.0, 0.0]


def test_criterio_6_unas_gafas_que_no_estaban():
    antes = [objeto("a smartphone", MOVIL)]
    gafas = objeto("sunglasses", GAFAS, (500, 500, 600, 550))
    despues = [objeto("a smartphone", MOVIL), gafas]
    assert de_mas(antes, despues) == [gafas]


def test_si_esta_todo_no_hay_nada_de_mas():
    antes = [objeto("a smartphone", MOVIL), objeto("a leather wallet", CARTERA)]
    despues = [objeto("a leather wallet", CARTERA), objeto("a smartphone", MOVIL)]
    assert de_mas(antes, despues) == []


def test_un_trozo_de_mas_de_un_objeto_que_estaba_no_cuenta():
    # Antes el llavero salió en una caja y después en dos. El segundo trozo se
    # queda sin pareja, pero se parece 0,4 a las llaves de antes.
    antes = [objeto("a bunch of keys", LLAVES)]
    trozo = [0.917, 0.0, 0.4, 0.0]
    despues = [objeto("a bunch of keys", LLAVES), objeto("a car key fob", trozo)]
    assert de_mas(antes, despues) == []


def test_faltan_las_llaves_y_aparecen_unas_gafas():
    antes = [objeto("a smartphone", MOVIL), objeto("a bunch of keys", LLAVES)]
    gafas = objeto("sunglasses", GAFAS, (500, 500, 600, 550))
    despues = [objeto("a smartphone", MOVIL), gafas]
    assert colores(antes, despues) == ["verde", "rojo"]
    assert de_mas(antes, despues) == [gafas]


def test_un_trozo_metido_en_un_objeto_reconocido_no_cuenta():
    # La clavija de los auriculares no se parece a nada de antes, pero su
    # caja está dentro de la de los auriculares, que sí se han reconocido.
    antes = [objeto("white wired earphones", CARTERA, (100, 100, 300, 300))]
    auriculares = objeto("white wired earphones", CARTERA, (100, 100, 300, 300))
    clavija = objeto("white wired earphones", GAFAS, (280, 250, 320, 320))
    assert de_mas(antes, [auriculares, clavija]) == []
