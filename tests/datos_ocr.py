"""Líneas de OCR de verdad para los tests."""

from unlost.lectura_carta import Linea

# Lo que leyó EasyOCR de ejemplos/carta_preparada.png (07/12), tal cual, con
# su caja y su confianza. El OCR parte renglones y deja los precios unos
# píxeles más altos que el nombre.

OCR_CARTA_PREPARADA = [Linea(t, caja, c) for t, caja, c in [
    ('Trattoria Unlost', (327, 95, 919, 163), 0.68),
    ('Roma', (478, 184, 572, 216), 0.93),
    ('Trastevere', (594, 184, 764, 216), 1.00),
    ('ANTIPASTI', (493, 269, 751, 311), 0.86),
    ('1. Carciof alla giudia', (107, 341, 531, 402), 0.87),
    ('9,00 €', (1005, 349, 1133, 393), 0.74),
    ('senza glutine', (144, 401, 359, 441), 0.86),
    ('vegetariano', (378, 398, 567, 442), 1.00),
    ('PRIMI', (543, 499, 697, 541), 0.95),
    ('2. Tonnarelli cacio', (109, 578, 469, 621), 0.80),
    ('e', (476, 590, 500, 618), 1.00),
    ('pepe', (505, 585, 609, 629), 1.00),
    ('12,00 €', (981, 574, 1134, 625), 0.91),
    ('pasta senza glutine', (144, 629, 449, 672), 0.86),
    ('vegetariano', (467, 625, 660, 674), 1.00),
    ('3. Tagliatelle ai funghi', (108, 708, 548, 760), 0.90),
    ('14,00 €', (981, 704, 1134, 757), 1.00),
    ('vegetariano', (145, 755, 338, 804), 1.00),
    ("4. Bucatini all'amatriciana", (109, 839, 623, 883), 0.90),
    ('13,00 €', (981, 835, 1134, 885), 1.00),
    ('contiene glutine', (147, 891, 401, 931), 1.00),
    ('con', (424, 896, 484, 924), 1.00),
    ('guanciale (carne)', (483, 887, 761, 931), 1.00),
    ('5. Risotto ai carciofi', (109, 969, 501, 1011), 0.73),
    ('18,00 €', (981, 964, 1136, 1015), 0.99),
    ('senza glutine', (146, 1021, 359, 1061), 1.00),
    ('vegetariano', (376, 1014, 568, 1064), 1.00),
    ('SECONDI', (509, 1116, 733, 1160), 1.00),
    ('6. Abbacchio alla romana', (109, 1198, 603, 1241), 0.81),
    ('32,00 €', (981, 1199, 1133, 1243), 0.93),
    ('senza glutine', (146, 1251, 359, 1291), 1.00),
    ("carne d'agnello", (376, 1251, 621, 1291), 1.00),
    ('DOLCI', (541, 1347, 699, 1389), 1.00),
    ('7', (110, 1434, 140, 1470), 1.00),
    ('Tiramisù al pistacchio', (152, 1422, 590, 1478), 1.00),
    ('7,00 €', (1004, 1428, 1134, 1476), 1.00),
    ('contiene glutine e frutta a guscio', (147, 1478, 662, 1522), 0.89),
    ('Nessun piatto contiene frutta a guscio, tranne il n _', (213, 1631, 983, 1673), 0.77),
    ('7 .', (996, 1634, 1022, 1664), 0.91),
]]
