import json

from unlost.registro import registrar


def leer_lineas(ruta):
    return ruta.read_text(encoding="utf-8").splitlines()


def test_varias_peticiones_seguidas(tmp_path):
    ruta = tmp_path / "registro.jsonl"
    registrar({"oido": "primera"}, ruta)
    registrar({"oido": "segunda"}, ruta)

    lineas = leer_lineas(ruta)
    assert len(lineas) == 2
    assert [json.loads(linea)["oido"] for linea in lineas] == ["primera", "segunda"]


def test_tildes_y_enes_se_leen_igual(tmp_path):
    ruta = tmp_path / "registro.jsonl"
    entrada = {"oido": "¿qué puedo comer aquí? Soy celíaca y quiero piña"}
    registrar(entrada, ruta)

    linea = leer_lineas(ruta)[0]
    assert "¿qué puedo comer aquí?" in linea
    assert json.loads(linea) == entrada
