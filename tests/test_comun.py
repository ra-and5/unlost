import ast
import json
import sys
import types
from collections import defaultdict
from pathlib import Path

from partes.comun import (
    COMPROBAR_TOKEN,
    ORDEN,
    RAIZ,
    VER_EJEMPLO,
    celda_codigo,
    celda_markdown,
    celdas_del_codigo,
    enlace,
    enlace_evidencia,
    imagen,
    instalacion,
    llamada_ver_ejemplo,
    nombre_en_ejemplos,
    sin_imports_internos,
    sin_titulo,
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
        assert codigo.startswith(f"#@title unlost/{nombre}.py\n")
        assert sin_titulo(codigo) == sin_imports_internos(original)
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


def test_el_enlace_salta_con_scrollto_a_la_celda_con_ese_id():
    # Colab no sigue los <a id> (12/12), pero sí #scrollTo=<id de la celda>.
    assert enlace("La carta", "carta") == "[La carta](#scrollTo=carta)"
    assert celda_markdown("## La carta", id="carta")["metadata"] == {"id": "carta"}
    assert celda_markdown("Texto")["metadata"] == {}


def test_la_celda_con_titulo_va_plegada_y_sin_titulo_queda_el_codigo():
    celda = celda_codigo("x = 1\n", titulo="unlost/perfil.py")
    assert "".join(celda["source"]) == "#@title unlost/perfil.py\nx = 1\n"
    assert celda["metadata"] == {"cellView": "form"}
    assert sin_titulo("".join(celda["source"])) == "x = 1\n"
    assert celda_codigo("ver_wer('1-base')")["metadata"] == {}


def test_la_imagen_va_dentro_del_markdown_en_base64(tmp_path):
    # Como en el cuaderno de la asignatura: Colab pierde los adjuntos del markdown.
    (tmp_path / "diagrama.jpg").write_bytes(b"JPG")
    (tmp_path / "grafica.png").write_bytes(b"PNG")
    assert imagen(tmp_path / "diagrama.jpg", "El pipeline") == "![El pipeline](data:image/jpeg;base64,SlBH)"
    assert imagen(tmp_path / "grafica.png", "Vueltas").startswith("![Vueltas](data:image/png;base64,")
    assert "adjuntos" not in celda_markdown.__code__.co_varnames


def test_el_enlace_a_una_evidencia_va_a_github_y_a_colab():
    texto = enlace_evidencia("2-carta")
    assert "(https://github.com/ra-and5/unlost/blob/main/evidencias/2-carta.ipynb)" in texto
    assert "(https://colab.research.google.com/github/ra-and5/unlost/blob/main/evidencias/2-carta.ipynb)" in texto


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
    ipython.Markdown = lambda texto: ("markdown", texto)
    ipython.HTML = lambda texto: ("html", texto)
    ipython.display = reproducidos.append
    monkeypatch.setitem(sys.modules, "IPython", types.ModuleType("IPython"))
    monkeypatch.setitem(sys.modules, "IPython.display", ipython)
    return reproducidos


TIEMPOS = {"oir": 1.23, "entender": 0.4, "hacer": 0.0, "hablar": 0.61}


def espacio_con(registro, respuestas, **extra):
    """El espacio del cuaderno con un atender de mentira que contesta, por orden, con cada
    respuesta (oído, elección, línea de registro) y la apunta en registro.jsonl."""
    pendientes = list(respuestas)

    def atender_de_mentira(audio, perfil, imagen=None):
        oido, eleccion, linea = pendientes.pop(0)
        with open(registro, "a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(linea, ensure_ascii=False) + "\n")
        return types.SimpleNamespace(oido=oido, eleccion=eleccion, texto="Vale.", audio="salidas/r.mp3",
                                     imagen_respuesta=extra.pop("imagen_respuesta", None))

    espacio = {"atender": atender_de_mentira, "PERFILES_DEMO": PERFILES_DEMO, "RUTA_REGISTRO": str(registro), **extra}
    exec(VER_EJEMPLO, espacio)
    return espacio


def test_la_tarjeta_enseña_lo_oido_la_seguridad_la_eleccion_y_los_tiempos_sin_el_json(tmp_path, monkeypatch, capsys):
    reproducidos = ipython_de_mentira(monkeypatch)
    linea = {"eleccion": "carta", "seguridades": {"carta": 0.92, "ninguna": 0.08}, "tiempos": TIEMPOS}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("¿Qué puedo comer aquí?", "carta", linea)])
    espacio["ver_ejemplo"]("ejemplos/1-base/c1.wav", "lucia", esperado="carta", frase="¿Qué puedo comer aquí?")

    salida = capsys.readouterr().out
    assert "Oye       «¿Qué puedo comer aquí?»  (se dijo «¿Qué puedo comer aquí?», WER 0 %)" in salida
    assert "carta    ██████████████████·· 0,92" in salida
    assert "Elige     carta ✓  (se esperaba carta)" in salida
    assert "Contesta  «Vale.»" in salida
    assert "Tarda     oír 1,2 s · entender 0,4 s · hacer 0,0 s · hablar 0,6 s" in salida
    assert '"seguridades"' not in salida
    assert reproducidos == ["ejemplos/1-base/c1.wav", "salidas/r.mp3"]


def test_la_tarjeta_marca_la_duda_como_pregunta_y_no_como_error(tmp_path, monkeypatch, capsys):
    ipython_de_mentira(monkeypatch)
    linea = {"seguridades": {"donde": 0.63, "ninguna": 0.37}}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("Where am I?", "duda", linea)])
    espacio["ver_ejemplo"]("a.wav", "tom", esperado="donde")
    salida = capsys.readouterr().out
    assert "Elige     duda ↺ pregunta  (se esperaba donde)" in salida
    assert "WER" not in salida


def test_la_tarjeta_marca_el_error(tmp_path, monkeypatch, capsys):
    ipython_de_mentira(monkeypatch)
    espacio = espacio_con(tmp_path / "registro.jsonl", [("Mira mi maleta", "control", {"seguridades": {"control": 0.77}})])
    espacio["ver_ejemplo"]("a.wav", "lucia", esperado="ninguna")
    assert "Elige     control ✗  (se esperaba ninguna)" in capsys.readouterr().out


def test_el_control_despues_enseña_las_dos_fotos_y_la_tabla(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    (tmp_path / "antes_marcada.jpg").write_bytes(b"antes")
    (tmp_path / "despues.jpg").write_bytes(b"despues")
    linea = {"control": {"momento": "despues", "objetos": [
        {"nombre": "llaves", "parecido": 0.0, "estado": "rojo"},
        {"nombre": "cartera", "parecido": 0.93, "estado": "verde"}]}}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "control", linea)],
                          imagen_respuesta=str(tmp_path / "antes_marcada.jpg"), CARPETA_SALIDAS=str(tmp_path / "salidas"))
    espacio["ver_ejemplo"]("a.wav", "lucia", "control", imagen=str(tmp_path / "despues.jpg"))

    html = next(r[1] for r in reproducidos if isinstance(r, tuple) and r[0] == "html")
    assert html.count("<img") == 2 and "Antes del escáner, marcada" in html and "Al recogerla" in html
    tabla = next(r[1] for r in reproducidos if isinstance(r, tuple) and r[0] == "markdown")
    assert "| llaves | 0,00 | rojo |" in tabla and "| cartera | 0,93 | verde |" in tabla


def test_la_foto_de_antes_borra_la_bandeja_vieja(tmp_path, monkeypatch):
    ipython_de_mentira(monkeypatch)
    borradas = []
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "control", {}), ("", "control", {})],
                          CARPETA_SALIDAS="salidas", borrar_bandeja=borradas.append)
    espacio["ver_ejemplo"]("a.wav", "lucia", "control", imagen="antes.jpg", bandeja_nueva=True)
    espacio["ver_ejemplo"]("b.wav", "lucia", "control", imagen="despues.jpg")
    assert borradas == ["salidas"]


def test_ver_ejemplo_enseña_la_pregunta_de_los_grises(tmp_path, monkeypatch, capsys):
    ipython_de_mentira(monkeypatch)
    linea = {"carta": {"platos": [{"nombre": "Ricotta", "color": "gris", "preguntas": ["Questo piatto contiene glutine?"]},
                                  {"nombre": "Cacio e pepe", "color": "verde", "preguntas": []}]}}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "carta", linea)], imagen_respuesta="marcada.jpg",
                          distancia_km=lambda a, b: 0.0, es_video=lambda ruta: False)
    espacio["ver_ejemplo"]("a.wav", "lucia", "carta", imagen="c.png")

    salida = capsys.readouterr().out
    assert "Al camarero\n  ? Ricotta: Questo piatto contiene glutine?" in salida
    assert "Cacio e pepe" not in salida


def test_ver_ejemplo_compara_los_colores_y_dice_los_km(tmp_path, monkeypatch, capsys):
    ipython_de_mentira(monkeypatch)
    linea = {"carta": {"platos": [{"nombre": "Carciofi", "color": "gris"}]},
             "donde": {"puntos": [{"lat": 41.0, "lon": 12.0}]}}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "carta", linea)], imagen_respuesta="marcada.jpg",
                          distancia_km=lambda a, b: 2.24, es_video=lambda ruta: ruta.endswith(".mp4"))
    espacio["ver_ejemplo"]("a.wav", "lucia", "carta", imagen="c.png", colores=[("Carciofi", "verde")], real=(41.0, 12.0))

    salida = capsys.readouterr().out
    assert "✗ 1. Carciofi: se esperaba verde, sale Carciofi, gris" in salida
    assert "cae a 2.2 km del sitio real" in salida


def test_ver_ejemplo_enseña_el_video_de_entrada(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "donde", {"donde": None})],
                          es_video=lambda ruta: ruta.endswith(".mp4"))
    espacio["ver_ejemplo"]("a.wav", "lucia", "donde", imagen="ejemplos/plaza.mp4", real=(41.0, 12.0))
    assert ("video", "ejemplos/plaza.mp4") in reproducidos


def test_el_wer_cuenta_sustituidas_borradas_y_añadidas_sin_tildes_ni_signos():
    espacio = {}
    exec(VER_EJEMPLO.replace("from IPython.display", "# from IPython.display"), espacio)
    errores = espacio["errores_de_palabra"]
    assert errores("¿Qué puedo comer aquí?", "que puedo comer aqui") == (0, 4)
    # El ejemplo de los apuntes: «hay en» se oye «hayan», una sustituida y una borrada
    assert errores("¿Qué hay en la imagen?", "¿Qué hayan la imagen?") == (2, 5)
    assert errores("Mira la bandeja", "Mira la bandeja ahora") == (1, 3)


def test_las_medidas_salen_solo_de_la_carpeta_pedida(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    lineas = [("¿Qué hayan la imagen?", "carta", {"tiempos": TIEMPOS}),
              ("Mira la bandeja", "control", {"tiempos": {**TIEMPOS, "oir": 0.5}}),
              ("Where am I?", "duda", {"tiempos": {**TIEMPOS, "oir": 0.7}}),
              ("Otra", "carta", {"tiempos": TIEMPOS})]
    espacio = espacio_con(tmp_path / "registro.jsonl", lineas)
    espacio["ver_ejemplo"]("ejemplos/1-base/a.wav", "lucia", "carta", frase="¿Qué hay en la imagen?")
    espacio["ver_ejemplo"]("ejemplos/1-base/b.wav", "lucia", "control", frase="Mira la bandeja")
    espacio["ver_ejemplo"]("ejemplos/1-base/c.wav", "tom", "donde")
    espacio["ver_ejemplo"]("ejemplos/2-carta/d.wav", "lucia", "carta", frase="Otra cosa distinta")
    reproducidos.clear()

    espacio["ver_wer"]("1-base")
    espacio["ver_tiempos"]("1-base")
    espacio["ver_matriz"]("1-base")
    wer, tiempos, matriz = (texto for _, texto in reproducidos)

    assert "| ¿Qué hay en la imagen? | ¿Qué hayan la imagen? | 40 % |" in wer
    assert "| **Total** (8 palabras) | | **25,0 %** |" in wer
    assert "Otra" not in wer
    assert "| oír | 1,23 s | 0,60 s |" in tiempos
    assert "| carta | **1** | · | · | · | · |" in matriz
    assert "| donde | · | · | · | · | 1 |" in matriz
    assert "**2 de 3** en la diagonal." in matriz


def test_ver_registro_enseña_la_ultima_linea_entera(tmp_path, monkeypatch, capsys):
    ipython_de_mentira(monkeypatch)
    espacio = espacio_con(tmp_path / "registro.jsonl", [("Hola", "ninguna", {"oido": "Hola", "tiempos": TIEMPOS})])
    espacio["ver_ejemplo"]("a.wav", "lucia", "ninguna")
    capsys.readouterr()
    espacio["ver_registro"]()
    assert '"oido": "Hola"' in capsys.readouterr().out


def test_los_nombres_de_la_celda_de_ejemplos_no_chocan_con_los_de_unlost():
    # En el cuaderno todo comparte espacio de nombres y el código de unlost/ va después,
    # así que un nombre repetido pisaría el de la celda (pasó con PASOS, de plato.py).
    import ast
    def nombres(codigo):
        arbol = ast.parse(codigo)
        return {n.name for n in arbol.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))} | {
            t.id for n in arbol.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    de_unlost = set().union(*(nombres(f.read_text(encoding="utf-8")) for f in (RAIZ / "unlost").glob("*.py")))
    assert nombres(VER_EJEMPLO) & de_unlost == set()


def test_la_celda_del_token_no_carga_huggingface_hub():
    # Va antes del pip: si cargase huggingface_hub, el pip lo actualizaría
    # por debajo y transformers fallaría al importar.
    assert "import huggingface_hub" not in COMPROBAR_TOKEN
    assert "from huggingface_hub" not in COMPROBAR_TOKEN
    assert 'userdata.get("HF_TOKEN")' in COMPROBAR_TOKEN


# Las medidas de cada parte

def test_medir_base_saca_una_fila_por_audio_sin_tarjeta_y_cuenta_en_la_matriz(tmp_path, monkeypatch, capsys):
    reproducidos = ipython_de_mentira(monkeypatch)
    lineas = [("¿Ya sale mi maleta?", "control", {"seguridades": {"control": 0.96, "ninguna": 0.04}}),
              ("Me están choriendo", "duda", {"seguridades": {"carta": 0.5, "ninguna": 0.5}})]
    espacio = espacio_con(tmp_path / "registro.jsonl", lineas)
    espacio["medir_base"]([("ejemplos/1-base/c2_ya_sale_mi_maleta.wav", "lucia", "ninguna", "¿Ya sale mi maleta?"),
                           ("ejemplos/1-base/libre_2.wav", "lucia", "ninguna", None)])

    assert capsys.readouterr().out == ""  # ni una tarjeta
    (_, tabla), = reproducidos
    assert "| c2_ya_sale_mi_maleta | ¿Ya sale mi maleta? | ninguna | control ✗ | control 0,96 |" in tabla
    assert "| libre_2 | Me están choriendo | ninguna | duda ↺ pregunta | carta 0,50 |" in tabla
    reproducidos.clear()
    espacio["ver_matriz"]("1-base")
    assert "**0 de 2** en la diagonal." in reproducidos[0][1]


def test_metricas_base_saca_wer_matriz_y_precision_recall(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    lineas = [("¿Qué puedo comer aquí?", "carta", {}), ("Mira mi maleta", "control", {}), ("Mira la bandeja", "control", {}),
              ("Where am I", "duda", {})]
    espacio = espacio_con(tmp_path / "registro.jsonl", lineas)
    for audio, esperado, frase in (("c1", "carta", "¿Qué puedo comer aquí?"), ("c6", "ninguna", "Mira mi maleta"),
                                   ("c3", "control", "Mira la bandeja"), ("c14", "donde", "Where am I?")):
        espacio["ver_ejemplo"](f"ejemplos/1-base/{audio}.wav", "lucia", esperado, frase=frase)
    reproducidos.clear()

    espacio["metricas_base"]("1-base")
    texto = reproducidos[0][1]
    assert texto.startswith("**WER de Whisper:** 0,0 % (0 de 13 palabras mal oídas, en 4 frases)")
    assert "| ninguna | · | 1 | · | · | · |" in texto
    assert "**2 de 4** en la diagonal." in texto
    assert "| control | 0,50 | 1,00 |" in texto  # la maleta sale control
    assert "| donde | - | 0,00 |" in texto  # nunca sale donde: sin precision


def test_metricas_carta_cuenta_los_colores_de_la_preparada_y_el_wer_una_vez_por_audio(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    preparada = {"carta": {"platos": [{"nombre": "Carciofi", "color": "gris"}, {"nombre": "Cacio", "color": "verde"},
                                      {"nombre": "Bucatini", "color": "rojo"}]}}
    real = {"carta": {"platos": [{"nombre": "Pizza", "color": "verde"}]}}
    plato = {"carta": None, "plato": {"nombre": "Cacio"}}
    espacio = espacio_con(tmp_path / "registro.jsonl",
                          [("¿Qué puedo pedir?", "carta", preparada), ("El Uno", "carta", plato), ("¿Qué puedo pedir?", "carta", real)],
                          imagen_respuesta="marcada.jpg", es_video=lambda r: False)
    espacio["ver_ejemplo"]("ejemplos/2-carta/c11.wav", "lucia", "carta", imagen="p.png", frase="¿Qué puedo pedir?",
                           colores=[("Carciofi", "verde"), ("Cacio", "verde"), ("Bucatini", "rojo")])
    espacio["ver_ejemplo"]("ejemplos/2-carta/c15.wav", "lucia", "carta", frase="El 1")
    espacio["ver_ejemplo"]("ejemplos/2-carta/c11.wav", "lucia", "carta", imagen="enzo.jpg", frase="¿Qué puedo pedir?")
    reproducidos.clear()

    espacio["metricas_carta"]("2-carta")
    texto = reproducidos[0][1]
    assert texto.startswith("**WER de Whisper:** 20,0 % (1 de 5 palabras mal oídas, en 2 frases)")
    assert "**Colores de la carta preparada** (3 platos)" in texto  # la carta real no tiene colores esperados
    assert "| verde | **1** | · | · | 1 | · |" in texto
    assert "| verde | 1,00 | 0,50 |" in texto


def test_ver_distancias_dice_si_acierta_duda_o_falla(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    lejos = {"Brașov": 1256.0, "Panteón": 0.6, "Castillo": 1.0}
    lineas = [("", "donde", {"donde": {"duda": False, "puntos": [{"lat": 0.0, "lon": 0.0}]}}),
              ("", "donde", {"donde": {"duda": False, "puntos": [{"lat": 1.0, "lon": 1.0}]}}),
              ("", "donde", {"donde": {"duda": True, "puntos": [{"lat": 2.0, "lon": 2.0}]}}),
              ("", "duda", {"donde": None})]
    reales = {(0.0, 0.0): "Panteón", (1.0, 1.0): "Brașov", (2.0, 2.0): "Castillo"}
    espacio = espacio_con(tmp_path / "registro.jsonl", lineas, imagen_respuesta="mapa.png", es_video=lambda r: False,
                          distancia_km=lambda punto, real: lejos[reales[punto]])
    for sitio in ("Panteón", "Brașov", "Castillo", "Alfama"):
        espacio["ver_ejemplo"](f"ejemplos/3-donde/{sitio}.wav", "lucia", "donde", imagen=f"{sitio}.jpg", real=(9.0, 9.0), sitio=sitio)
    reproducidos.clear()

    espacio["ver_distancias"]("3-donde")
    tabla = reproducidos[0][1]
    assert "| Panteón | Lucía | Vale. | 0,6 km | ✓ acierta |" in tabla
    assert "| Brașov | Lucía | Vale. | 1256,0 km | ✗ falla |" in tabla
    assert "| Castillo | Lucía | Vale. | 1,0 km | ↺ duda |" in tabla
    assert "| Alfama | Lucía | Vale. | - | ↺ duda |" in tabla  # el clasificador dudó y no miró la foto
    assert tabla.endswith("**1** acierta · **2** duda · **1** falla")


def test_metricas_control_compara_cada_objeto_con_lo_esperado(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    antes = {"control": {"momento": "antes", "objetos": [{"nombre": "a bunch of keys", "parecido": None, "estado": None}]}}
    despues = {"control": {"momento": "despues", "objetos": [
        {"nombre": "a bunch of keys", "parecido": 0.0, "estado": "rojo"},
        {"nombre": "a car key fob", "parecido": 0.26, "estado": "gris"},
        {"nombre": "a leather wallet", "parecido": 0.93, "estado": "verde"}]}}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "control", antes), ("", "control", despues)],
                          CARPETA_SALIDAS=str(tmp_path), NOMBRES={})
    espacio["ver_ejemplo"]("ejemplos/4-control/a.wav", "lucia", "control", imagen="antes.jpg", sitio="Antes")
    espacio["ver_ejemplo"]("ejemplos/4-control/b.wav", "lucia", "control", imagen="falta.jpg", sitio="Sin las llaves",
                           faltan=["a bunch of keys", "a car key fob"])
    reproducidos.clear()

    espacio["metricas_control"]("4-control")
    texto = reproducidos[0][1]
    assert texto.startswith("**Objetos de las fotos de después** (3)")  # la foto de antes no cuenta
    assert "| verde | **1** | · | · |" in texto
    assert "| rojo | · | 1 | **1** |" in texto
    assert "| rojo | 1,00 | 0,50 |" in texto


def test_la_tarjeta_del_control_nombra_los_objetos_en_español(tmp_path, monkeypatch):
    reproducidos = ipython_de_mentira(monkeypatch)
    (tmp_path / "marcada.jpg").write_bytes(b"x")
    (tmp_path / "despues.jpg").write_bytes(b"x")
    linea = {"control": {"momento": "despues", "objetos": [{"nombre": "a car key fob", "parecido": 0.51, "estado": "verde"}]}}
    espacio = espacio_con(tmp_path / "registro.jsonl", [("", "control", linea)], imagen_respuesta=str(tmp_path / "marcada.jpg"),
                          CARPETA_SALIDAS=str(tmp_path), NOMBRES={"a car key fob": {"es": "el mando del coche"}})
    espacio["ver_ejemplo"]("a.wav", "lucia", "control", imagen=str(tmp_path / "despues.jpg"))
    tabla = next(r[1] for r in reproducidos if isinstance(r, tuple) and r[0] == "markdown")
    assert "| el mando del coche | 0,51 | verde |" in tabla
