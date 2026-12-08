"""Pintar la salida. Un recuadro de color por cosa marcada, con su etiqueta
encima, sobre la foto que vieron las gafas. Lo usa la carta y lo pueden usar
las demás funcionalidades."""

from dataclasses import dataclass
from pathlib import Path

COLORES = {  # RGB
    "verde": (46, 160, 67),
    "amarillo": (230, 180, 0),
    "rojo": (210, 40, 40),
    "gris": (140, 140, 140),
}


# Una letra con «€», «£» y «≈», que la de Pillow por defecto no tiene. DejaVu
# viene con matplotlib (en Colab siempre está) y en muchos Linux.
LETRAS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"]


def _letra(tamano: int):
    from PIL import ImageFont

    candidatas = list(LETRAS)
    try:
        import matplotlib

        candidatas.append(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf"))
    except ImportError:
        pass
    for ruta in candidatas:
        try:
            return ImageFont.truetype(ruta, tamano)
        except OSError:
            continue
    return ImageFont.load_default(size=tamano)  # sin símbolos de moneda, pero no falla


@dataclass
class Marca:
    caja: tuple       # (x0, y0, x1, y1)
    color: str        # una clave de COLORES
    etiqueta: str = ""


def marcar(foto: str, marcas: list[Marca], salida: str) -> str:
    """Guarda en «salida» la foto con sus marcas y devuelve la ruta."""
    from PIL import Image, ImageDraw

    imagen = Image.open(foto).convert("RGB")
    dibujo = ImageDraw.Draw(imagen)
    grosor = max(3, imagen.width // 300)
    letra = _letra(max(14, imagen.height // 45))
    for marca in marcas:
        color = COLORES[marca.color]
        dibujo.rectangle(marca.caja, outline=color, width=grosor)
        if marca.etiqueta:
            x, y = marca.caja[0], marca.caja[1]
            fondo = dibujo.textbbox((x, y), marca.etiqueta, font=letra, anchor="lb")
            dibujo.rectangle(fondo, fill=color)
            dibujo.text((x, y), marca.etiqueta, fill=(255, 255, 255), font=letra, anchor="lb")
    imagen.save(salida, "JPEG", quality=90)
    return salida
