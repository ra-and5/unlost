import pytest

from unlost.clasificador import decidir


@pytest.mark.parametrize(
    "seguridades, esperada",
    [
        ({"carta": 0.90, "timo": 0.05, "maleta": 0.03, "ninguna": 0.02}, "carta"),
        ({"carta": 0.05, "timo": 0.85, "maleta": 0.05, "ninguna": 0.05}, "timo"),
        ({"carta": 0.02, "timo": 0.03, "maleta": 0.92, "ninguna": 0.03}, "maleta"),
        ({"carta": 0.05, "timo": 0.05, "maleta": 0.05, "ninguna": 0.85}, "ninguna"),
    ],
)
def test_elige_la_opcion_clara(seguridades, esperada):
    decision = decidir(seguridades)
    assert decision.eleccion == esperada
    assert esperada in decision.motivo


def test_duda_si_ninguna_llega_al_umbral():
    decision = decidir({"carta": 0.40, "timo": 0.30, "maleta": 0.20, "ninguna": 0.10})
    assert decision.eleccion == "duda"
    assert "umbral" in decision.motivo
    assert decision.candidatas == ("carta", "timo")


def test_duda_si_carta_y_timo_estan_cerca():
    # Criterio 6, «¿esto está bien?» delante de una carta para turistas.
    decision = decidir({"carta": 0.55, "timo": 0.40, "maleta": 0.03, "ninguna": 0.02})
    assert decision.eleccion == "duda"
    assert "margen" in decision.motivo
    assert decision.candidatas == ("carta", "timo")


def test_duda_con_ninguna_primera_pregunta_entre_funcionalidades():
    decision = decidir({"carta": 0.10, "timo": 0.35, "maleta": 0.10, "ninguna": 0.45})
    assert decision.eleccion == "duda"
    assert decision.candidatas == ("timo", "carta")


def test_etiqueta_desconocida_es_duda():
    decision = decidir({"carta": 0.10, "tiempo": 0.90})
    assert decision.eleccion == "duda"
    assert "tiempo" in decision.motivo
