import json
from pathlib import Path

from exportar_notebook import ORDEN, RAIZ, exportar, sin_imports_internos


def leer_notebook(tmp_path):
    ruta = exportar(tmp_path / "unlost.ipynb")
    return json.loads(ruta.read_text(encoding="utf-8"))


def celdas_de_codigo(notebook):
    return ["".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"]


def test_es_un_notebook_valido(tmp_path):
    notebook = leer_notebook(tmp_path)
    assert notebook["nbformat"] == 4
    for celda in notebook["cells"]:
        assert celda["cell_type"] in ("markdown", "code")
        assert isinstance(celda["source"], list)


def test_hay_un_titulo_y_un_codigo_por_archivo_en_orden(tmp_path):
    notebook = leer_notebook(tmp_path)
    titulos = [
        "".join(c["source"]).splitlines()[0]
        for c in notebook["cells"]
        if c["cell_type"] == "markdown" and "".join(c["source"]).startswith("## ")
    ]
    assert titulos == [f"## {n}. `{nombre}.py`" for n, nombre in enumerate(ORDEN, start=1)]


def test_el_codigo_es_el_del_repo_sin_imports_internos(tmp_path):
    codigos = celdas_de_codigo(leer_notebook(tmp_path))[1:]  # la primera es la instalación
    assert len(codigos) == len(ORDEN)
    for codigo, nombre in zip(codigos, ORDEN):
        original = (RAIZ / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        assert codigo == sin_imports_internos(original)


def test_no_queda_ningun_import_de_unlost(tmp_path):
    for codigo in celdas_de_codigo(leer_notebook(tmp_path)):
        assert "from unlost" not in codigo
        assert "import unlost" not in codigo


def test_no_se_olvida_ningun_archivo_de_unlost():
    archivos = {p.stem for p in (RAIZ / "unlost").glob("*.py")} - {"__init__"}
    assert archivos == set(ORDEN)


def test_sin_imports_internos_solo_quita_esas_lineas():
    codigo = "import json\nfrom unlost.perfil import Perfil\nx = 1\n"
    assert sin_imports_internos(codigo) == "import json\nx = 1\n"
