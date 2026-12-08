"""La foto marcada, con una imagen pequeña hecha en el test."""

import pytest

PIL = pytest.importorskip("PIL")
from PIL import Image  # noqa: E402

from unlost.imagen import COLORES, Marca, marcar  # noqa: E402


def parecido(pixel, color, tolerancia=40):
    # JPEG cambia un poco los colores al comprimir.
    return all(abs(a - b) <= tolerancia for a, b in zip(pixel, color))


@pytest.fixture
def foto(tmp_path):
    ruta = tmp_path / "carta.jpg"
    Image.new("RGB", (400, 300), "white").save(ruta)
    return str(ruta)


def test_un_recuadro_del_color_de_cada_plato(foto, tmp_path):
    salida = str(tmp_path / "salidas" / "c11_que_puedo_pedir.jpg")
    (tmp_path / "salidas").mkdir()
    marcas = [Marca((20, 40, 180, 100), "verde", "12 €"), Marca((20, 150, 180, 210), "gris", "? Questo piatto contiene glutine?")]
    assert marcar(foto, marcas, salida) == salida

    pintada = Image.open(salida).convert("RGB")
    assert pintada.size == (400, 300)
    # Un píxel del borde izquierdo de cada recuadro, a media altura.
    assert parecido(pintada.getpixel((21, 70)), COLORES["verde"])
    assert parecido(pintada.getpixel((21, 180)), COLORES["gris"])
    # Fuera de los recuadros, la foto sigue igual.
    assert parecido(pintada.getpixel((300, 280)), (255, 255, 255))


def test_cada_color_de_la_carta_tiene_su_rgb():
    assert set(COLORES) == {"verde", "amarillo", "rojo", "gris"}


def test_sin_marcas_guarda_la_foto_tal_cual(foto, tmp_path):
    salida = str(tmp_path / "igual.jpg")
    marcar(foto, [], salida)
    assert parecido(Image.open(salida).convert("RGB").getpixel((200, 150)), (255, 255, 255))
