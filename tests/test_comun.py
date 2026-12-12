import ast
import json
import sys
import types
from collections import defaultdict
from pathlib import Path

from partes.comun import (
    ORDEN,
    RAIZ,
    VER_EJEMPLO,
    ancla,
    celdas_del_codigo,
    instalacion,
    llamada_ver_ejemplo,
    nombre_en_ejemplos,
    sin_imports_internos,
    subir_ejemplos,
)
from unlost.perfil import PERFILES_DEMO


def textos(celdas):
    return ["".join(c["source"]) for c in celdas]


def codigos(celdas):
    return [t for c, t in zip(celdas, textos(celdas)) if c["cell_type"] == "code"]


def test_un_titulo_y_un_codigo_por_archivo_en_orden():
    titulos = [t.splitlines()[0] for t in textos(celdas_del_codigo()) if ".py`" in t.splitlines()[0]]
    assert titulos == [f"### {n}. `{nombre}.py`" for n, nombre in enumerate(ORDEN, start=1)]


def test_el_codigo_es_el_del_repo_sin_imports_internos():
    for codigo, nombre in zip(codigos(celdas_del_codigo()), ORDEN):
        original = (RAIZ / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        assert codigo == sin_imports_internos(original)
        assert "from unlost" not in codigo and "import unlost" not in codigo


def test_cada_celda_del_codigo_es_python_valido():
    # Un import de unlost en varias líneas deja los nombres sueltos al quitar
    # la primera, y en Colab salta un error de sintaxis.
    for codigo in codigos(celdas_del_codigo()):
        compile(codigo, "celda", "exec")


def test_no_se_olvida_ningun_archivo_de_unlost():
    archivos = {p.stem for p in (RAIZ / "unlost").glob("*.py")} - {"__init__"}
    assert archivos == set(ORDEN)


def test_sin_imports_internos_solo_quita_esas_lineas():
    codigo = "import json\nfrom unlost.perfil import Perfil\nx = 1\n"
    assert sin_imports_internos(codigo) == "import json\nx = 1\n"


def test_ningun_nombre_de_primer_nivel_se_repite_entre_archivos():
    # En el notebook todo comparte espacio de nombres, y un nombre repetido
    # pisaría al de un archivo anterior sin avisar.
    donde = defaultdict(list)
    for nombre in ORDEN:
        for nodo in ast.parse((RAIZ / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")).body:
            if isinstance(nodo, (ast.FunctionDef, ast.ClassDef)):
                donde[nodo.name].append(nombre)
            elif isinstance(nodo, (ast.Assign, ast.AnnAssign)):
                objetivos = nodo.targets if isinstance(nodo, ast.Assign) else [nodo.target]
                donde.update({t.id: donde[t.id] + [nombre] for t in objetivos if isinstance(t, ast.Name)})
    assert {n: a for n, a in donde.items() if len(a) > 1} == {}


def test_la_instalacion_junta_lo_comun_y_lo_de_la_parte_sin_repetir():
    assert instalacion([]) == '!pip install -q openai-whisper gTTS "transformers>=4.57" torchvision'
    assert instalacion(["geoclip==1.3.0", "gTTS"]).endswith('torchvision geoclip==1.3.0')
    assert "easyocr" not in instalacion([])


def test_el_ancla_es_una_etiqueta_html():
    assert ancla("carta") == '<a id="carta"></a>\n\n'


def test_nombre_en_ejemplos_deja_la_ruta_dentro_de_ejemplos():
    assert nombre_en_ejemplos("ejemplos/3-donde/donde_castillo.mp4") == "3-donde/donde_castillo.mp4"
    assert nombre_en_ejemplos("1-base/libre_1.wav") == "1-base/libre_1.wav"


def colab_de_mentira(monkeypatch, *subidas):
    """Cambia google.colab.files por uno que «sube» los archivos dados, como Colab,
    dejando una copia en la carpeta actual. Cada llamada sube lo siguiente de subidas."""
    llamadas = []

    def upload():
        subidos = subidas[len(llamadas)] if len(llamadas) < len(subidas) else {}
        llamadas.append(True)
        for nombre, datos in subidos.items():
            Path(nombre).write_bytes(datos)
        return subidos

    colab = types.ModuleType("google.colab")
    colab.files = types.SimpleNamespace(upload=upload)
    monkeypatch.setitem(sys.modules, "google", types.ModuleType("google"))
    monkeypatch.setitem(sys.modules, "google.colab", colab)
    return llamadas


def test_sin_los_ejemplos_pide_la_carpeta_entera_y_los_guarda_en_ella(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    llamadas = colab_de_mentira(monkeypatch, {"c10.wav": b"RIFF1", "castillo.mp4": b"MP4"})

    exec(subir_ejemplos(["3-donde/c10.wav", "3-donde/castillo.mp4"]), {})

    salida = capsys.readouterr().out
    assert llamadas == [True]
    assert "Faltan 2 archivos de ejemplos/3-donde/: c10.wav, castillo.mp4" in salida
    assert "Sube todo lo de la carpeta ejemplos/3-donde/" in salida
    assert (tmp_path / "ejemplos" / "3-donde" / "c10.wav").read_bytes() == b"RIFF1"
    assert (tmp_path / "ejemplos" / "3-donde" / "castillo.mp4").read_bytes() == b"MP4"
    assert not (tmp_path / "c10.wav").exists()
    assert "Ya están todos en ejemplos/" in salida


def test_el_cuaderno_de_entrega_pide_carpeta_por_carpeta(tmp_path, monkeypatch, capsys):
    # El mismo audio en dos carpetas se guarda en cada una.
    monkeypatch.chdir(tmp_path)
    llamadas = colab_de_mentira(monkeypatch, {"c10.wav": b"RIFF1", "libre_1.wav": b"RIFF2"}, {"c10.wav": b"RIFF1"})

    exec(subir_ejemplos(["1-base/c10.wav", "1-base/libre_1.wav", "3-donde/c10.wav"]), {})

    salida = capsys.readouterr().out
    assert llamadas == [True, True]
    assert salida.index("ejemplos/1-base/") < salida.index("ejemplos/3-donde/")
    assert (tmp_path / "ejemplos" / "1-base" / "libre_1.wav").read_bytes() == b"RIFF2"
    assert (tmp_path / "ejemplos" / "3-donde" / "c10.wav").read_bytes() == b"RIFF1"


def test_con_la_carpeta_pero_sin_un_archivo_pide_solo_esa_carpeta(tmp_path, monkeypatch, capsys):
    # Antes solo miraba la carpeta, y con un archivo de menos salía «rate must be specified».
    monkeypatch.chdir(tmp_path)
    (tmp_path / "ejemplos" / "1-base").mkdir(parents=True)
    (tmp_path / "ejemplos" / "1-base" / "c1.wav").write_bytes(b"RIFF1")
    (tmp_path / "ejemplos" / "4-control").mkdir()
    (tmp_path / "ejemplos" / "4-control" / "antes.jpg").write_bytes(b"JPG")
    llamadas = colab_de_mentira(monkeypatch, {})

    exec(subir_ejemplos(["1-base/c1.wav", "1-base/c2.wav", "4-control/antes.jpg"]), {})

    salida = capsys.readouterr().out
    assert llamadas == [True]
    assert "Faltan 1 archivos de ejemplos/1-base/: c2.wav" in salida
    assert "4-control" not in salida
    assert "Siguen faltando: 1-base/c2.wav" in salida


def test_con_todos_los_ejemplos_no_pide_nada(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "ejemplos" / "1-base").mkdir(parents=True)
    (tmp_path / "ejemplos" / "1-base" / "c1.wav").write_bytes(b"RIFF1")
    llamadas = colab_de_mentira(monkeypatch, {"c1.wav": b"RIFF1"})

    exec(subir_ejemplos(["1-base/c1.wav"]), {})

    assert llamadas == []
    assert capsys.readouterr().out == ""


def test_la_celda_pasa_la_imagen_solo_si_el_ejemplo_la_tiene():
    assert llamada_ver_ejemplo("ejemplos/c1.wav", "lucia", "carta") == (
        "ver_ejemplo('ejemplos/c1.wav', 'lucia', esperado='carta')"
    )
    assert llamada_ver_ejemplo("ejemplos/c10.wav", "lucia", "donde", "ejemplos/paseo.mp4") == (
        "ver_ejemplo('ejemplos/c10.wav', 'lucia', esperado='donde', imagen='ejemplos/paseo.mp4')"
    )


def test_la_celda_pasa_los_colores_esperados():
    llamada = llamada_ver_ejemplo("ejemplos/c11.wav", "lucia", "carta", "ejemplos/carta.png", [["Carciofi", "verde"]])
    assert llamada.endswith("colores=[('Carciofi', 'verde')])")


def ipython_de_mentira(monkeypatch):
    # IPython no está en el portátil, así que se cambia por uno de mentira.
    reproducidos = []
    ipython = types.ModuleType("IPython.display")
    ipython.Audio = lambda ruta: ruta
    ipython.Image = lambda filename, width=None: filename
    ipython.Video = lambda ruta, embed=False, width=None: ("video", ruta)
    ipython.display = reproducidos.append
    monkeypatch.setitem(sys.modules, "IPython", types.ModuleType("IPython"))
    monkeypatch.setitem(sys.modules, "IPython.display", ipython)
    return reproducidos


def test_ver_ejemplo_enseña_la_respuesta_y_su_linea_de_registro(tmp_path, monkeypatch, capsys):
    reproducidos = ipython_de_mentira(monkeypatch)
    registro = tmp_path / "registro.jsonl"
    imagenes = []

    def atender_de_mentira(audio, perfil, imagen=None):
        imagenes.append(imagen)
        registro.write_text(json.dumps({"eleccion": "carta", "oido": "¿qué puedo comer aquí?"}) + "\n")
        return types.SimpleNamespace(
            oido="¿qué puedo comer aquí?", eleccion="carta",
            texto="Vale, miro la carta.", audio="salidas/c1.mp3", imagen_respuesta=None,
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


def test_ver_ejemplo_compara_los_colores_y_dice_los_km(tmp_path, monkeypatch, capsys):
    ipython_de_mentira(monkeypatch)
    registro = tmp_path / "registro.jsonl"
    linea = {"carta": {"platos": [{"nombre": "Carciofi", "color": "gris"}]},
             "donde": {"puntos": [{"lat": 41.0, "lon": 12.0}]}}

    def atender_de_mentira(audio, perfil, imagen=None):
        registro.write_text(json.dumps(linea) + "\n")
        return types.SimpleNamespace(oido="", eleccion="carta", texto="", audio=None, imagen_respuesta="marcada.jpg")

    espacio = {"atender": atender_de_mentira, "PERFILES_DEMO": PERFILES_DEMO, "RUTA_REGISTRO": str(registro),
               "distancia_km": lambda a, b: 2.24, "es_video": lambda ruta: ruta.endswith(".mp4")}
    exec(VER_EJEMPLO, espacio)
    espacio["ver_ejemplo"]("a.wav", "lucia", "carta", imagen="c.png", colores=[("Carciofi", "verde")], real=(41.0, 12.0))

    salida = capsys.readouterr().out
    assert "✗ 1. Carciofi: se esperaba verde, sale Carciofi, gris" in salida
    assert "cae a 2.2 km del sitio real" in salida


def test_ver_ejemplo_enseña_el_video_de_entrada(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    registro = tmp_path / "registro.jsonl"

    def atender_de_mentira(audio, perfil, imagen=None):
        registro.write_text(json.dumps({"donde": None}) + "\n")
        return types.SimpleNamespace(oido="", eleccion="donde", texto="", audio=None, imagen_respuesta=None)

    espacio = {"atender": atender_de_mentira, "PERFILES_DEMO": PERFILES_DEMO, "RUTA_REGISTRO": str(registro),
               "es_video": lambda ruta: ruta.endswith(".mp4")}
    exec(VER_EJEMPLO, espacio)
    espacio["ver_ejemplo"]("a.wav", "lucia", "donde", imagen="ejemplos/plaza.mp4", real=(41.0, 12.0))
    assert ("video", "ejemplos/plaza.mp4") in reproducidos
