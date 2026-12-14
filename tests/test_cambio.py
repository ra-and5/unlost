"""Cambio de moneda con un servicio de mentira, sin red (criterios 5 y 6)."""

import pytest

from unlost.cambio import CAMBIO_FIJO, FECHA_FIJO, URL_CAMBIO, cambio, importe, precio_convertido


def web_que_responde(de, a):
    # Lo que devolvió Frankfurter el 07/12 para EUR → GBP.
    return {"amount": 1.0, "base": de, "date": "2026-12-04", "rates": {a: 0.83413}}


def web_que_falla(de, a):
    raise OSError("sin conexión")


def test_criterio_5_convierte_con_el_cambio_de_la_web():
    c = cambio("EUR", "GBP", pedir=web_que_responde)
    assert (c.origen, c.fecha, c.tipo) == ("web", "2026-12-04", 0.83413)
    assert precio_convertido(12, "EUR", c, "en") == "12 € ≈ 10.01 £"
    assert precio_convertido(12, "EUR", c, "es") == "12 € ≈ 10,01 £"


def test_criterio_6_sin_web_usa_la_tabla_fija_con_su_fecha():
    c = cambio("EUR", "GBP", pedir=web_que_falla)
    assert (c.origen, c.fecha) == ("fijo", FECHA_FIJO)
    assert c.tipo == pytest.approx(CAMBIO_FIJO["GBP"])
    assert precio_convertido(12, "EUR", c, "es") == "12 € ≈ 10,02 £"


def test_la_tabla_fija_cruza_dos_monedas_que_no_son_el_euro():
    c = cambio("GBP", "USD", pedir=web_que_falla)
    assert c.tipo == pytest.approx(CAMBIO_FIJO["USD"] / CAMBIO_FIJO["GBP"])


def test_respuesta_de_la_web_sin_la_moneda_usa_la_tabla():
    c = cambio("EUR", "GBP", pedir=lambda de, a: {"date": "2026-12-04", "rates": {}})
    assert c.origen == "fijo"


def test_moneda_que_no_tiene_nadie_no_se_convierte():
    c = cambio("EUR", "XYZ", pedir=web_que_falla)
    assert c is None
    assert precio_convertido(12, "EUR", c, "es") == "12 €"


def test_misma_moneda_no_pregunta_a_la_web():
    def no_me_llames(de, a):
        raise AssertionError("no hacía falta preguntar")

    c = cambio("EUR", "EUR", pedir=no_me_llames)
    assert c.origen == "sin cambio"
    assert precio_convertido(18, "EUR", c, "es") == "18 €"


def test_importe_redondo_sin_decimales_y_con_coma_en_espanol():
    assert importe(12.0, "EUR", "es") == "12 €"
    assert importe(12.5, "EUR", "es") == "12,50 €"
    assert importe(12.5, "EUR", "en") == "12.50 €"


def test_la_url_pide_solo_las_dos_monedas():
    assert URL_CAMBIO.format(de="EUR", a="GBP") == "https://api.frankfurter.dev/v1/latest?base=EUR&symbols=GBP"


def test_yuan_sin_web_usa_la_tabla_fija_con_su_fecha():
    # Criterio 6 con una carta china: 128 元 para Lucía, en euros.
    c = cambio("CNY", "EUR", pedir=web_que_falla)
    assert (c.origen, c.fecha) == ("fijo", FECHA_FIJO)
    assert precio_convertido(128, "CNY", c, "es") == "128 元 ≈ 17,79 €"
