import json

import pytest

from exportar_notebook import PIEZAS, construir_cuaderno, exportar_cuadernos, nombre_del_cuaderno
from partes import comun
from partes.comun import ORDEN, RAIZ


def textos(notebook):
    return ["".join(c["source"]) for c in notebook["cells"]]


def codigos(notebook):
    return [comun.sin_titulo("".join(c["source"])) for c in notebook["cells"] if c["cell_type"] == "code"]


def test_se_escribe_un_cuaderno_por_pieza_con_su_numero(tmp_path):
    rutas = exportar_cuadernos(tmp_path)
    assert [r.name for r in rutas] == ["1-base.ipynb", "2-carta.ipynb", "3-donde.ipynb", "4-control.ipynb"]
    for ruta in rutas:
        assert json.loads(ruta.read_text(encoding="utf-8"))["nbformat"] == 4


@pytest.mark.parametrize("numero,pieza", list(enumerate(PIEZAS, start=1)))
def test_cada_cuaderno_instala_y_pide_solo_lo_suyo(numero, pieza):
    notebook = construir_cuaderno(pieza, numero)
    codigo = codigos(notebook)
    if getattr(pieza, "HF_TOKEN", False):
        assert codigo.pop(0) == comun.COMPROBAR_TOKEN
    assert codigo[0] == comun.instalacion(pieza.PAQUETES)
    assert codigo[1] == comun.subir_ejemplos(pieza.archivos(RAIZ))
    assert codigo[2] == comun.VER_EJEMPLO


@pytest.mark.parametrize("numero,pieza", list(enumerate(PIEZAS, start=1)))
def test_cada_cuaderno_lleva_todo_el_codigo_y_su_parte_entera(numero, pieza):
    notebook = construir_cuaderno(pieza, numero)
    texto = textos(notebook)
    assert sum(f"`{nombre}.py`" in t for t in texto for nombre in ORDEN) >= len(ORDEN)
    propios = ["".join(c["source"]) for c in pieza.principal(RAIZ) + pieza.a_fondo(RAIZ)]
    assert texto[-len(propios):] == propios


@pytest.mark.parametrize("numero,pieza", list(enumerate(PIEZAS, start=1)))
def test_cada_cuaderno_tiene_las_anclas_de_sus_enlaces(numero, pieza):
    cuaderno = construir_cuaderno(pieza, numero)
    texto = "\n".join(textos(cuaderno))
    ids = {c["metadata"].get("id") for c in cuaderno["cells"]}
    for destino in (pieza.ANCLA, f"anexo-{pieza.ANEXO.lower()}"):
        assert f"](#scrollTo={destino})" in texto and destino in ids
    assert "<a id=" not in texto


def test_el_cuaderno_de_la_base_no_pide_gpu_ni_geoclip_ni_fotos():
    notebook = construir_cuaderno(PIEZAS[0], 1)
    assert "accelerator" not in notebook["metadata"]
    assert "geoclip" not in codigos(notebook)[0]
    assert ".jpg" not in codigos(notebook)[1] and ".png" not in codigos(notebook)[1]


def test_los_de_las_funcionalidades_piden_gpu():
    for numero, pieza in list(enumerate(PIEZAS, start=1))[1:]:
        assert construir_cuaderno(pieza, numero)["metadata"]["accelerator"] == "GPU"


def test_los_cuadernos_del_repo_estan_al_dia():
    # Si falla, falta ejecutar python scripts/exportar_notebook.py.
    for numero, pieza in enumerate(PIEZAS, start=1):
        guardado = json.loads((RAIZ / "cuadernos" / nombre_del_cuaderno(numero, pieza)).read_text(encoding="utf-8"))
        assert guardado == construir_cuaderno(pieza, numero)
