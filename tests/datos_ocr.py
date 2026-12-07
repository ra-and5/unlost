"""Líneas de OCR de verdad para los tests."""

from unlost.lectura_carta import Linea

# Lo que leyó EasyOCR de ejemplos/carta_preparada.png, la versión sin
# ligaduras del 07/12, tal cual, con su caja y su confianza. El OCR parte
# renglones, deja los precios unos píxeles más altos o más bajos que el nombre
# y lee «7 . Tiramisù», con un espacio antes del punto.

OCR_CARTA_PREPARADA = [Linea(t, caja, c) for t, caja, c in [
    ('Trattoria Unlost', (323, 95, 921, 163), 0.92),
    ('Roma', (478, 184, 570, 216), 1.00),
    ('Trastevere', (594, 184, 764, 216), 1.00),
    ('ANTIPASTI', (491, 269, 751, 311), 0.71),
    ('1. Carciofi alla', (109, 349, 395, 391), 0.97),
    ('giudia', (394, 340, 531, 402), 1.00),
    ('9,00 €', (1005, 349, 1133, 393), 0.97),
    ('senza glutine', (144, 401, 359, 441), 0.86),
    ('vegetariano', (378, 394, 570, 444), 1.00),
    ('PRIMI', (543, 499, 697, 541), 0.95),
    ('2. Tonnarelli cacio', (109, 578, 469, 621), 0.90),
    ('e', (476, 590, 500, 618), 1.00),
    ('pepe', (505, 584, 609, 628), 0.59),
    ('12,00 €', (983, 579, 1133, 623), 0.81),
    ('pasta senza glutine', (144, 629, 449, 672), 0.68),
    ('vegetariano', (470, 624, 662, 674), 1.00),
    ('3. Tagliatelle ai funghi', (108, 708, 546, 760), 0.80),
    ('14,00 €', (983, 709, 1133, 753), 0.63),
    ('vegetariano', (145, 755, 338, 804), 1.00),
    ("4. Bucatini all'amatriciana", (109, 839, 619, 883), 0.79),
    ('13,00 €', (983, 839, 1133, 883), 0.93),
    ('contiene glutine', (147, 891, 403, 931), 1.00),
    ('con', (426, 896, 486, 924), 0.74),
    ('guanciale (carne)', (487, 887, 765, 931), 0.99),
    ('5. Risotto ai carciofi', (109, 969, 503, 1011), 0.76),
    ('18,00 €', (981, 965, 1136, 1015), 0.93),
    ('senza glutine', (146, 1021, 359, 1061), 1.00),
    ('vegetariano', (378, 1014, 570, 1064), 1.00),
    ('SECONDI', (507, 1116, 733, 1160), 1.00),
    ('6. Abbacchio alla romana', (109, 1198, 601, 1241), 0.76),
    ('32,00 €', (983, 1199, 1133, 1243), 0.72),
    ('senza glutine', (146, 1251, 359, 1291), 1.00),
    ("carne d'agnello", (379, 1251, 623, 1291), 1.00),
    ('DOLCI', (541, 1347, 699, 1391), 0.79),
    ('7 . Tiramisù al pistacchio', (110, 1421, 588, 1478), 0.66),
    ('7,00 €', (1006, 1428, 1134, 1476), 0.87),
    ('contiene glutine e frutta a guscio', (147, 1478, 664, 1522), 0.92),
    ('Nessun piatto contiene frutta a guscio, tranne il n', (210, 1626, 984, 1675), 0.67),
    ('7 .', (996, 1634, 1024, 1666), 0.99),
]]
