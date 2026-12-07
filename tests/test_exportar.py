import json
import sys
import types
from pathlib import Path

from exportar_notebook import (
    EJEMPLOS,
    LIBRES,
    ORDEN,
    RAIZ,
    SUBIR_EJEMPLOS,
    VER_EJEMPLO,
    exportar,
    llamada_ver_ejemplo,
    sin_imports_internos,
)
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


def test_hay_un_ejemplo_por_criterio_del_1_al_7_y_el_10():
    # El 8 (registro) y el 9 (voz) se ven en todos los ejemplos.
    assert {e["criterio"] for e in ejemplos()} == set(range(1, 8)) | {10}


def test_cada_funcionalidad_tiene_su_ejemplo():
    assert {e["esperado"] for e in ejemplos()} >= {"carta", "cinta", "preparar", "album"}


def test_ya_no_quedan_ejemplos_del_timo():
    for ejemplo in ejemplos():
        assert "timando" not in ejemplo["audio"] and "pagando" not in ejemplo["audio"]
    audios = {p.name for p in (RAIZ / "ejemplos").glob("*.wav")}
    assert not audios & {"c2_me_estan_timando.wav", "c2_pagando_de_mas.wav", "c6_merece_la_pena.wav"}


def test_criterio_6_duda_entre_cinta_y_preparar():
    (criterio_6,) = [e for e in ejemplos() if e["criterio"] == 6]
    assert criterio_6["frase"] == "Mira mi maleta"
    assert criterio_6["esperado"] == "duda"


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
        assert celda == llamada_ver_ejemplo(
            ejemplo["audio"], ejemplo["perfil"], ejemplo["esperado"], ejemplo.get("imagen")
        )


def test_la_celda_pasa_la_imagen_solo_si_el_ejemplo_la_tiene():
    assert llamada_ver_ejemplo("ejemplos/c1.wav", "lucia", "carta") == (
        "ver_ejemplo('ejemplos/c1.wav', 'lucia', esperado='carta')"
    )
    assert llamada_ver_ejemplo("ejemplos/c2.wav", "lucia", "cinta", "ejemplos/cinta.mp4") == (
        "ver_ejemplo('ejemplos/c2.wav', 'lucia', esperado='cinta', imagen='ejemplos/cinta.mp4')"
    )


def test_ver_ejemplo_enseña_la_respuesta_y_su_linea_de_registro(tmp_path, monkeypatch, capsys):
    # IPython no está en el portátil, así que se cambia por uno de mentira.
    reproducidos = []
    ipython = types.ModuleType("IPython.display")
    ipython.Audio = lambda ruta: ruta
    ipython.display = reproducidos.append
    monkeypatch.setitem(sys.modules, "IPython", types.ModuleType("IPython"))
    monkeypatch.setitem(sys.modules, "IPython.display", ipython)

    registro = tmp_path / "registro.jsonl"
    imagenes = []

    def atender_de_mentira(audio, perfil, imagen=None):
        imagenes.append(imagen)
        registro.write_text(json.dumps({"eleccion": "carta", "oido": "¿qué puedo comer aquí?"}) + "\n")
        return types.SimpleNamespace(
            oido="¿qué puedo comer aquí?", eleccion="carta",
            texto="Vale, miro la carta.", audio="salidas/c1.mp3",
        )

    espacio = {"atender": atender_de_mentira, "PERFILES_DEMO": PERFILES_DEMO, "RUTA_REGISTRO": str(registro)}
    exec(VER_EJEMPLO, espacio)
    espacio["ver_ejemplo"]("ejemplos/c1.wav", "lucia", esperado="carta")
    espacio["ver_ejemplo"]("ejemplos/c1.wav", "lucia", esperado="carta", imagen="ejemplos/carta.jpg")

    salida = capsys.readouterr().out
    assert "Elección: carta (se esperaba carta)" in salida
    assert "Respuesta: Vale, miro la carta." in salida
    assert '"oido": "¿qué puedo comer aquí?"' in salida
    assert reproducidos == ["ejemplos/c1.wav", "salidas/c1.mp3"] * 2
    assert imagenes == [None, "ejemplos/carta.jpg"]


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


def test_la_prueba_a_ciegas_usa_las_opciones_nuevas():
    # Supuesto 4 del design. «Me están choriendo» ya no tiene funcionalidad, y
    # libre_5, «¿Está bien el precio que me cobra por este plato?», es de la
    # carta ahora que no existe el timo.
    assert [l["esperado"] for l in libres()] == ["carta", "ninguna", "preparar", "ninguna", "carta"]


def colab_de_mentira(monkeypatch, subidos):
    """Cambia google.colab.files por uno que «sube» los archivos dados, como Colab,
    dejando una copia en la carpeta actual."""
    llamadas = []

    def upload():
        llamadas.append(True)
        for nombre, datos in subidos.items():
            Path(nombre).write_bytes(datos)
        return subidos

    colab = types.ModuleType("google.colab")
    colab.files = types.SimpleNamespace(upload=upload)
    monkeypatch.setitem(sys.modules, "google", types.ModuleType("google"))
    monkeypatch.setitem(sys.modules, "google.colab", colab)
    return llamadas


def test_sin_carpeta_de_ejemplos_pide_los_audios_y_los_guarda_ahi(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    llamadas = colab_de_mentira(monkeypatch, {"c1.wav": b"RIFF1", "libre_1.wav": b"RIFF2"})

    exec(SUBIR_EJEMPLOS, {})

    assert llamadas == [True]
    assert (tmp_path / "ejemplos" / "c1.wav").read_bytes() == b"RIFF1"
    assert (tmp_path / "ejemplos" / "libre_1.wav").read_bytes() == b"RIFF2"
    assert not (tmp_path / "c1.wav").exists()


def test_con_carpeta_de_ejemplos_no_pide_nada(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "ejemplos").mkdir()
    llamadas = colab_de_mentira(monkeypatch, {"c1.wav": b"RIFF1"})

    exec(SUBIR_EJEMPLOS, {})

    assert llamadas == []


def test_los_audios_se_piden_antes_del_primer_ejemplo(tmp_path):
    codigos = celdas_de_codigo(leer_notebook(tmp_path))
    primera_demo = next(i for i, c in enumerate(codigos) if c.startswith("ver_ejemplo("))
    assert SUBIR_EJEMPLOS in codigos[:primera_demo]


def test_ningun_nombre_de_primer_nivel_se_repite_entre_archivos():
    # En el notebook todo comparte espacio de nombres, y un nombre repetido
    # pisaría al de un archivo anterior sin avisar.
    import ast
    from collections import defaultdict

    donde = defaultdict(list)
    for nombre in ORDEN:
        for nodo in ast.parse((RAIZ / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")).body:
            if isinstance(nodo, (ast.FunctionDef, ast.ClassDef)):
                donde[nodo.name].append(nombre)
            elif isinstance(nodo, (ast.Assign, ast.AnnAssign)):
                objetivos = nodo.targets if isinstance(nodo, ast.Assign) else [nodo.target]
                donde.update({t.id: donde[t.id] + [nombre] for t in objetivos if isinstance(t, ast.Name)})
    assert {n: a for n, a in donde.items() if len(a) > 1} == {}
