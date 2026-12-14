"""Cambio de moneda. El del día lo da Frankfurter (tipos del Banco Central
Europeo, gratis y sin clave). Si no responde, se usa una tabla fija con su fecha,
para que Unlost siga funcionando sin internet."""

import json
import urllib.request
from dataclasses import dataclass

URL_CAMBIO = "https://api.frankfurter.dev/v1/latest?base={de}&symbols={a}"
ESPERA = 5  # segundos que se espera a la web antes de usar la tabla fija

# Lo que vale 1 euro en cada moneda, sacado de Frankfurter el 15/12/2026.
FECHA_FIJO = "2026-12-14"
CAMBIO_FIJO = {"EUR": 1.0, "GBP": 0.83538, "USD": 1.0754, "JPY": 174.07, "CHF": 0.9306, "CNY": 7.1966}

SIMBOLOS = {"EUR": "€", "GBP": "£", "USD": "$", "JPY": "¥", "CHF": "CHF", "CNY": "元"}


@dataclass
class Cambio:
    de: str
    a: str
    tipo: float         # cuántas unidades de «a» vale una de «de»
    origen: str         # web, fijo o sin cambio (misma moneda)
    fecha: str | None   # día del tipo, para el registro

    def convertir(self, importe: float) -> float:
        return importe * self.tipo


def pedir_a_la_web(de: str, a: str) -> dict:
    with urllib.request.urlopen(URL_CAMBIO.format(de=de, a=a), timeout=ESPERA) as respuesta:
        return json.load(respuesta)


def cambio(de: str, a: str, pedir=pedir_a_la_web) -> Cambio | None:
    """El cambio de la moneda «de» a la moneda «a». None si ni la web ni la
    tabla fija tienen alguna de las dos, y entonces no se convierte."""
    if de == a:
        return Cambio(de, a, 1.0, "sin cambio", None)
    try:
        datos = pedir(de, a)
        return Cambio(de, a, float(datos["rates"][a]), "web", datos["date"])
    except Exception:
        # Sin red, error del servicio o moneda que no tiene: se usa la tabla.
        if de in CAMBIO_FIJO and a in CAMBIO_FIJO:
            return Cambio(de, a, CAMBIO_FIJO[a] / CAMBIO_FIJO[de], "fijo", FECHA_FIJO)
        return None


def importe(cantidad: float, moneda: str, idioma: str) -> str:
    """«12 €» o «10,01 £». Sin decimales si es redondo, y la coma o el punto
    según el idioma del perfil."""
    texto = f"{cantidad:.0f}" if round(cantidad, 2) == int(cantidad) else f"{cantidad:.2f}"
    if idioma == "es":
        texto = texto.replace(".", ",")
    return f"{texto} {SIMBOLOS.get(moneda, moneda)}"


def precio_convertido(cantidad: float, moneda: str, cambio_: Cambio | None, idioma: str) -> str:
    """«12 € ≈ 10,01 £», o solo «12 €» si no hay que convertir o no se puede."""
    if cambio_ is None or cambio_.origen == "sin cambio":
        return importe(cantidad, moneda, idioma)
    return f"{importe(cantidad, moneda, idioma)} ≈ {importe(cambio_.convertir(cantidad), cambio_.a, idioma)}"
