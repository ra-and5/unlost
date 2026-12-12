"""El cuaderno de comparación de modelos del plato está al día con su script."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from hacer_comparar_plato import SALIDA, construir, platos


def test_el_repo_tiene_el_cuaderno_de_comparacion_al_dia():
    assert json.loads(SALIDA.read_text(encoding="utf-8")) == construir()


def test_compara_los_7_platos_de_la_carta_preparada_con_su_descripcion():
    leidos = platos()
    assert len(leidos) == 7
    assert leidos[0] == {"nombre": "Carciofi alla giudia", "descripcion": "carciofi fritti · vegetariano"}
