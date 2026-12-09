"""La lógica del control con vectores de mentira, sin OWLv2 ni DINOv2. Los
números de cada criterio son los de la historia."""

from unlost.control import (
    NOMBRES,
    UMBRAL_ESTA,
    UMBRAL_FALTA,
    Objeto,
    borrar_bandeja,
    de_mas,
    emparejar,
    estado,
    estados,
    frase_antes,
    frase_despues,
    guardar_bandeja,
    leer_bandeja,
)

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


def test_criterio_1_nombra_lo_que_ve_una_vez_cada_cosa():
    nombres = ["a smartphone", "a bunch of keys", "a bunch of keys", "a wristwatch"]
    assert frase_antes(nombres, "es") == "Veo en tu bandeja el móvil, las llaves y el reloj."


def test_criterio_2_con_una_botella_avisa():
    texto = frase_antes(["a smartphone", "a water bottle"], "es")
    assert texto.startswith("Veo en tu bandeja el móvil y la botella de agua.")
    assert "líquidos" in texto


def test_criterio_9_si_no_ve_nada_lo_dice():
    assert frase_antes([], "es") == "No veo los objetos de la bandeja. Mírala otra vez."


def test_criterio_3_frase_de_todo():
    nombres = ["a smartphone", "a leather wallet"]
    assert frase_despues(nombres, ["verde", "verde"], [], "es") == "Lo tienes todo."


def test_criterio_4_frase_de_lo_que_falta():
    nombres = ["a smartphone", "a leather wallet", "a bunch of keys"]
    assert frase_despues(nombres, ["verde", "rojo", "verde"], [], "es") == "Te falta la cartera."
    assert frase_despues(nombres, ["verde", "verde", "rojo"], [], "es") == "Te faltan las llaves."


def test_un_objeto_en_varios_trozos_se_dice_una_vez():
    nombres = ["a bunch of keys", "a car key fob", "a car key fob", "a wristwatch"]
    texto = frase_despues(nombres, ["rojo", "rojo", "rojo", "verde"], [], "es")
    assert texto == "Te faltan las llaves y el mando del coche."


def test_criterio_5_de_dos_moviles_falta_uno():
    nombres = ["a smartphone", "a smartphone"]
    assert frase_despues(nombres, ["verde", "rojo"], [], "es") == "Te falta el móvil."


def test_criterio_6_frase_de_algo_que_no_estaba():
    texto = frase_despues(["a smartphone"], ["verde"], ["sunglasses"], "es")
    assert texto == "Hay algo que no estaba en tu bandeja (las gafas de sol). Mira si es tuyo."


def test_criterio_7_frase_de_lo_dudoso():
    nombres = ["a smartphone", "a wristwatch"]
    assert frase_despues(nombres, ["verde", "gris"], [], "es") == "Comprueba el reloj."


def test_criterio_10_en_ingles():
    nombres = ["a smartphone", "a leather wallet"]
    assert frase_despues(nombres, ["verde", "rojo"], [], "en") == "You're missing your wallet."


def test_cada_nombre_tiene_las_dos_lenguas():
    for nombre in NOMBRES:
        assert NOMBRES[nombre]["es"] != "" and NOMBRES[nombre]["en"] != ""


def test_criterio_8_sin_bandeja_guardada(tmp_path):
    assert leer_bandeja(str(tmp_path)) is None


def test_la_bandeja_se_guarda_se_lee_y_se_borra(tmp_path):
    carpeta = str(tmp_path)
    objetos = [objeto("a smartphone", MOVIL, (1, 2, 30, 40)), objeto("a bunch of keys", LLAVES)]
    guardar_bandeja("antes.jpg", objetos, carpeta)
    assert leer_bandeja(carpeta) == ("antes.jpg", objetos)
    borrar_bandeja(carpeta)
    assert leer_bandeja(carpeta) is None


def test_un_trozo_rojo_pegado_a_un_objeto_verde_sale_gris():
    # El mando salió en dos cajas antes; después solo se encuentra una.
    antes = [objeto("a car key fob", MOVIL, (100, 100, 200, 200)),
             objeto("a car key fob", CARTERA, (150, 150, 210, 210))]
    despues = [objeto("a car key fob", MOVIL)]
    assert estados(antes, emparejar(antes, despues)) == ["verde", "gris"]


def test_si_falta_el_objeto_entero_sus_trozos_siguen_rojos():
    antes = [objeto("a bunch of keys", LLAVES, (100, 100, 200, 200)),
             objeto("a car key fob", CARTERA, (150, 150, 210, 210)),
             objeto("a smartphone", MOVIL, (500, 500, 600, 600))]
    despues = [objeto("a smartphone", MOVIL)]
    assert estados(antes, emparejar(antes, despues)) == ["rojo", "rojo", "verde"]
