import json
import sys
import types

from exportar_notebook import EJEMPLOS, LIBRES, ORDEN, RAIZ, VER_EJEMPLO, exportar, sin_imports_internos
from unlost.clasificador import OPCIONES
from unlost.perfil import PERFILES_DEMO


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
        if c["cell_type"] == "markdown" and ".py`" in "".join(c["source"]).splitlines()[0]
    ]
    assert titulos == [f"## {n}. `{nombre}.py`" for n, nombre in enumerate(ORDEN, start=1)]


def test_el_codigo_es_el_del_repo_sin_imports_internos(tmp_path):
    # La primera es la instalación, y después de los archivos viene la demo.
    codigos = celdas_de_codigo(leer_notebook(tmp_path))[1:1 + len(ORDEN)]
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


def ejemplos():
    return json.loads((RAIZ / EJEMPLOS).read_text(encoding="utf-8"))


def test_hay_un_ejemplo_por_criterio_del_1_al_7():
    assert {e["criterio"] for e in ejemplos()} == set(range(1, 8))


def test_cada_ejemplo_tiene_perfil_y_eleccion_validos():
    for ejemplo in ejemplos():
        assert ejemplo["perfil"] in PERFILES_DEMO
        assert ejemplo["esperado"] in OPCIONES + ("duda",)
        assert ejemplo["audio"].startswith("ejemplos/")


def celdas_de_seccion(notebook, titulo):
    """Celdas de código entre el título de sección dado y el siguiente título ## ."""
    dentro, codigos = False, []
    for celda in notebook["cells"]:
        texto = "".join(celda["source"])
        if celda["cell_type"] == "markdown" and texto.startswith("## "):
            dentro = texto.startswith(titulo)
        elif dentro and celda["cell_type"] == "code":
            codigos.append(texto)
    return codigos


def test_hay_una_celda_de_demo_por_ejemplo(tmp_path):
    demos = [c for c in celdas_de_seccion(leer_notebook(tmp_path), "## Demo") if c.startswith("ver_ejemplo(")]
    assert len(demos) == len(ejemplos())
    for celda, ejemplo in zip(demos, ejemplos()):
        assert repr(ejemplo["audio"]) in celda
        assert repr(ejemplo["perfil"]) in celda


def test_ver_ejemplo_enseña_la_respuesta_y_su_linea_de_registro(tmp_path, monkeypatch, capsys):
    # IPython no está en el portátil, así que se cambia por uno de mentira.
    reproducidos = []
    ipython = types.ModuleType("IPython.display")
    ipython.Audio = lambda ruta: ruta
    ipython.display = reproducidos.append
    monkeypatch.setitem(sys.modules, "IPython", types.ModuleType("IPython"))
    monkeypatch.setitem(sys.modules, "IPython.display", ipython)

    registro = tmp_path / "registro.jsonl"

    def atender_de_mentira(audio, perfil):
        registro.write_text(json.dumps({"eleccion": "carta", "oido": "¿qué puedo comer aquí?"}) + "\n")
        return types.SimpleNamespace(
            oido="¿qué puedo comer aquí?", eleccion="carta",
            texto="Vale, miro la carta.", audio="respuesta.mp3",
        )

    espacio = {"atender": atender_de_mentira, "PERFILES_DEMO": PERFILES_DEMO, "RUTA_REGISTRO": str(registro)}
    exec(VER_EJEMPLO, espacio)
    espacio["ver_ejemplo"]("ejemplos/c1.wav", "lucia", esperado="carta")

    salida = capsys.readouterr().out
    assert "Elección: carta (se esperaba carta)" in salida
    assert "Respuesta: Vale, miro la carta." in salida
    assert '"oido": "¿qué puedo comer aquí?"' in salida
    assert reproducidos == ["ejemplos/c1.wav", "respuesta.mp3"]


def test_todos_los_audios_de_la_demo_existen():
    for ejemplo in ejemplos():
        assert (RAIZ / ejemplo["audio"]).is_file(), ejemplo["audio"]


def libres():
    return json.loads((RAIZ / LIBRES).read_text(encoding="utf-8"))


def test_los_libres_no_dan_la_frase_y_son_validos():
    for libre in libres():
        assert "frase" not in libre
        assert libre["perfil"] in PERFILES_DEMO
        assert libre["esperado"] in OPCIONES + ("duda",)
        assert (RAIZ / LIBRES.parent / libre["audio"]).is_file(), libre["audio"]


def test_hay_una_celda_por_audio_libre_en_la_prueba_a_ciegas(tmp_path):
    celdas = celdas_de_seccion(leer_notebook(tmp_path), "## Prueba a ciegas")
    assert len(celdas) == len(libres())
    for celda, libre in zip(celdas, libres()):
        assert celda == (
            f"ver_ejemplo('ejemplos/{libre['audio']}', {libre['perfil']!r}, esperado={libre['esperado']!r})"
        )
