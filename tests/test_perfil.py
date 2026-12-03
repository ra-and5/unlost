import pytest

from unlost.perfil import Perfil


def datos(**cambios):
    base = dict(
        idioma="es",
        moneda="EUR",
        alergias=["gluten"],
        dieta="vegetariana",
        presupuesto_plato=15.0,
        destino="Roma",
        dias=4,
        equipaje="cabina",
    )
    base.update(cambios)
    return base


def test_perfil_completo():
    perfil = Perfil(**datos())
    assert perfil.idioma == "es"
    assert perfil.moneda == "EUR"
    assert perfil.alergias == ["gluten"]
    assert perfil.dieta == "vegetariana"
    assert perfil.presupuesto_plato == 15.0
    assert perfil.destino == "Roma"
    assert perfil.dias == 4
    assert perfil.equipaje == "cabina"


def test_equipaje_no_valido():
    with pytest.raises(ValueError, match="equipaje"):
        Perfil(**datos(equipaje="mochila"))


def test_idioma_no_admitido():
    with pytest.raises(ValueError, match="idioma.*es, en"):
        Perfil(**datos(idioma="fr"))
