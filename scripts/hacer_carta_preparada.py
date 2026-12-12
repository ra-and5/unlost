"""Dibuja ejemplos/2-carta/carta_preparada.png, la carta de prueba de la demo.

Uso: python scripts/hacer_carta_preparada.py

Cada plato lleva su descripción y, entre paréntesis, los números de sus
alérgenos según el Reglamento (UE) 1169/2011, menos las tagliatelle, que no
llevan ninguno para que salgan grises. Al pie va la leyenda del reglamento.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "ejemplos" / "2-carta" / "carta_preparada.png"
LETRAS = Path("/usr/share/fonts/truetype/dejavu")

ANCHO, ALTO = 1240, 1754
FONDO, BORDE, TINTA = (250, 244, 233), (140, 30, 30), (40, 30, 25)

SECCIONES = [
    ("ANTIPASTI", [
        ("1. Carciofi alla giudia", "9,00 €", "carciofi fritti · vegetariano (9)"),
    ]),
    ("PRIMI", [
        ("2. Tonnarelli cacio e pepe", "12,00 €", "pasta senza glutine, pecorino, pepe · vegetariano (7)"),
        ("3. Tagliatelle ai funghi", "14,00 €", "funghi porcini · vegetariano"),
        ("4. Bucatini all'amatriciana", "13,00 €", "guanciale, pecorino, pomodoro (1, 3, 7)"),
        ("5. Risotto ai carciofi", "18,00 €", "carciofi, burro · vegetariano (7, 9)"),
    ]),
    ("SECONDI", [
        ("6. Abbacchio alla romana", "32,00 €", "agnello al forno, patate (12)"),
    ]),
    ("DOLCI", [
        ("7. Tiramisù al pistacchio", "7,00 €", "savoiardi, mascarpone, pistacchio (1, 3, 7, 8)"),
    ]),
]
LEYENDA = [
    "Allergeni (Reg. UE 1169/2011)",
    "1 glutine · 2 crostacei · 3 uova · 4 pesce · 5 arachidi · 6 soia · 7 latte",
    "8 frutta a guscio · 9 sedano · 10 senape · 11 sesamo · 12 solfiti · 13 lupini · 14 molluschi",
]


def letra(nombre: str, tamano: int):
    return ImageFont.truetype(str(LETRAS / nombre), tamano)


def dibujar() -> Image.Image:
    imagen = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(imagen)
    d.rectangle((40, 40, ANCHO - 40, ALTO - 40), outline=BORDE, width=4)
    centro, izquierda, derecha = ANCHO // 2, 110, ANCHO - 110

    d.text((centro, 130), "Trattoria Unlost", font=letra("DejaVuSerif-Bold.ttf", 64), fill=BORDE, anchor="mm")
    d.text((centro, 200), "Roma · Trastevere", font=letra("DejaVuSerif-Italic.ttf", 28), fill=TINTA, anchor="mm")

    y = 290
    for seccion, platos in SECCIONES:
        d.text((centro, y), seccion, font=letra("DejaVuSerif-Bold.ttf", 36), fill=BORDE, anchor="mm")
        y += 75
        for nombre, precio, descripcion in platos:
            d.text((izquierda, y), nombre, font=letra("DejaVuSerif.ttf", 36), fill=TINTA, anchor="lm")
            d.text((derecha, y), precio, font=letra("DejaVuSerif.ttf", 36), fill=TINTA, anchor="rm")
            d.text((izquierda + 40, y + 48), descripcion, font=letra("DejaVuSerif-Italic.ttf", 26), fill=TINTA, anchor="lm")
            y += 125
        y += 15

    d.line((izquierda, y, derecha, y), fill=BORDE, width=2)
    y += 45
    for i, linea in enumerate(LEYENDA):
        fuente = letra("DejaVuSerif-BoldItalic.ttf" if i == 0 else "DejaVuSerif-Italic.ttf", 24 if i == 0 else 22)
        d.text((centro, y), linea, font=fuente, fill=TINTA, anchor="mm")
        y += 40
    return imagen


if __name__ == "__main__":
    dibujar().save(SALIDA)
    print(f"Carta escrita en {SALIDA}")
