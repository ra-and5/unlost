import json
import sys
import types
from pathlib import Path

from exportar_notebook import (
    CONTROL,
    DONDE,
    INSTALACION,
    CARTA,
    COMPARACION_EN_LA_ENTREGA,
    construir_comparacion,
    COMPARAR_MODELOS,
    INSTALAR_4_BITS,
    INTENTO_QWEN,
    LIMITE_CLASIFICADOR_CIEGAS,
    LIMITE_CLASIFICADOR_DEMO,
    RESULTADO_COMPARACION,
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


def test_cada_celda_de_codigo_es_python_valido(tmp_path):
    # Un import de unlost en varias líneas deja los nombres sueltos al quitar
    # la primera, y en Colab salta un error de sintaxis.
    for codigo in celdas_de_codigo(leer_notebook(tmp_path)):
        lineas = []
        for linea in codigo.splitlines():
            if not linea.startswith("!"):
                lineas.append(linea)
        compile("\n".join(lineas), "celda", "exec")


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
    assert {e["esperado"] for e in ejemplos()} >= {"carta", "cinta", "control", "donde"}


def test_ya_no_quedan_ejemplos_del_timo():
    for ejemplo in ejemplos():
        assert "timando" not in ejemplo["audio"] and "pagando" not in ejemplo["audio"]
    audios = {p.name for p in (RAIZ / "ejemplos").glob("*.wav")}
    assert not audios & {"c2_me_estan_timando.wav", "c2_pagando_de_mas.wav", "c6_merece_la_pena.wav"}


def test_criterio_6_duda_entre_cinta_y_control():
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
    ipython.Image = lambda filename: filename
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
    # carta ahora que no existe el timo. libre_3 pide preparar la maleta, y
    # desde que el control sustituye a preparar lo correcto es ninguna.
    assert [l["esperado"] for l in libres()] == ["carta", "ninguna", "ninguna", "ninguna", "carta"]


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


def carta():
    return json.loads((RAIZ / CARTA).read_text(encoding="utf-8"))


def ejemplos_de_la_carta():
    c = carta()
    return c["como_funciona"] + c["cartas_reales"] + [c["cartel"]]


def test_existen_las_fotos_y_los_audios_de_la_carta():
    for ejemplo in ejemplos_de_la_carta():
        assert (RAIZ / ejemplo["audio"]).is_file(), ejemplo["audio"]
        assert (RAIZ / ejemplo["imagen"]).is_file(), ejemplo["imagen"]
        assert ejemplo["perfil"] in PERFILES_DEMO


def test_como_funciona_con_la_carta_preparada_y_los_colores_decididos():
    lucia, tom = carta()["como_funciona"]
    assert lucia["imagen"] == tom["imagen"] == "ejemplos/carta_preparada.png"
    assert (lucia["perfil"], lucia["audio"]) == ("lucia", "ejemplos/c11_que_puedo_pedir.wav")
    assert (tom["perfil"], tom["audio"]) == ("tom", "ejemplos/c12_what_can_i_order.wav")
    # Lo que decidió el autor el 07/12, plato a plato.
    assert [c for _, c in lucia["esperado"]] == ["verde", "verde", "gris", "rojo", "amarillo", "rojo", "rojo"]
    assert [c for _, c in tom["esperado"]] == ["verde", "verde", "verde", "verde", "amarillo", "amarillo", "rojo"]


def test_las_cartas_reales_de_roma_y_el_cartel():
    c = carta()
    assert [(r["imagen"], r["perfil"]) for r in c["cartas_reales"]] == [
        ("ejemplos/carta_rione_13.jpg", "lucia"), ("ejemplos/carta_rione_13.jpg", "tom"),
        ("ejemplos/carta_da_enzo.jpg", "lucia"), ("ejemplos/carta_voglia_di_pizza.jpg", "lucia"),
        ("ejemplos/carta_mama_eat.jpg", "lucia"),
    ]
    rione_tom = c["cartas_reales"][1]
    assert rione_tom["audio"] == "ejemplos/c12_what_can_i_order.wav"
    assert c["cartel"]["criterio"] == 9
    assert c["cartel"]["imagen"] == "ejemplos/cartel_metro_roma.jpg"
    assert c["cartel"]["audio"] == "ejemplos/c13_que_puedo_pedir_cartel.wav"


def test_la_carta_en_el_notebook_en_dos_partes_y_el_cartel_al_final(tmp_path):
    notebook = leer_notebook(tmp_path)
    titulos = ["".join(c["source"]).splitlines()[0] for c in notebook["cells"] if c["cell_type"] == "markdown"]
    inicio = titulos.index("## La carta sin sustos")
    assert titulos[inicio + 1] == "### Cómo funciona"
    assert "### Pruebas con cartas reales de Roma" in titulos
    assert titulos.index("### Pruebas con cartas reales de Roma") < titulos.index("### Criterio 9 · Un cartel del metro")
    textos = ["".join(c["source"]) for c in notebook["cells"]]
    assert any("hecha por nosotros" in t for t in textos)
    assert any("icono de hoja" in t for t in textos)


def test_hay_una_celda_por_ejemplo_de_la_carta(tmp_path):
    celdas = [c for c in celdas_de_seccion(leer_notebook(tmp_path), "## La carta sin sustos")
              if c.startswith("ver_ejemplo(")]
    assert len(celdas) == len(ejemplos_de_la_carta())
    for celda, ejemplo in zip(celdas, ejemplos_de_la_carta()):
        assert celda == llamada_ver_ejemplo(
            ejemplo["audio"], ejemplo["perfil"], "carta", ejemplo["imagen"], ejemplo.get("esperado")
        )


def test_ver_ejemplo_enseña_la_foto_marcada_y_compara_los_colores(tmp_path, monkeypatch, capsys):
    reproducidos = []
    ipython = types.ModuleType("IPython.display")
    ipython.Audio = lambda ruta: ("audio", ruta)
    ipython.Image = lambda filename: ("imagen", filename)
    ipython.display = reproducidos.append
    monkeypatch.setitem(sys.modules, "IPython", types.ModuleType("IPython"))
    monkeypatch.setitem(sys.modules, "IPython.display", ipython)

    registro = tmp_path / "registro.jsonl"
    platos = [{"nombre": "Carciof alla giudia", "color": "verde"}, {"nombre": "Tonnarelli", "color": "gris"}]
    registro.write_text(json.dumps({"carta": {"platos": platos}}) + "\n")

    def atender_de_mentira(audio, perfil, imagen=None):
        return types.SimpleNamespace(oido="¿qué puedo pedir?", eleccion="carta", texto="Te recomiendo…",
                                     audio="salidas/c11.mp3", imagen_respuesta="salidas/c11_carta.jpg")

    espacio = {"atender": atender_de_mentira, "PERFILES_DEMO": PERFILES_DEMO, "RUTA_REGISTRO": str(registro)}
    exec(VER_EJEMPLO, espacio)
    esperado = [("Carciofi alla giudia", "verde"), ("Tonnarelli cacio e pepe", "verde"), ("Tiramisù", "rojo")]
    espacio["ver_ejemplo"]("ejemplos/c11.wav", "lucia", esperado="carta", imagen="ejemplos/carta.png", colores=esperado)

    assert ("imagen", "salidas/c11_carta.jpg") in reproducidos
    salida = capsys.readouterr().out
    assert "Colores (2 platos leídos, 3 esperados)" in salida
    assert "✓ 1. Carciofi alla giudia: se esperaba verde, sale Carciof alla giudia, verde" in salida
    assert "✗ 2. Tonnarelli cacio e pepe: se esperaba verde, sale Tonnarelli, gris" in salida
    assert "✗ 3. Tiramisù: se esperaba rojo, sale no leído" in salida


def test_la_celda_pasa_los_colores_esperados():
    assert llamada_ver_ejemplo("ejemplos/c11.wav", "lucia", "carta", "ejemplos/c.png", [["A", "verde"]]) == (
        "ver_ejemplo('ejemplos/c11.wav', 'lucia', esperado='carta', imagen='ejemplos/c.png', colores=[('A', 'verde')])"
    )


def test_el_intento_con_qwen_va_antes_de_los_ejemplos_de_la_carta(tmp_path):
    celdas = leer_notebook(tmp_path)["cells"]
    textos = ["".join(c["source"]) for c in celdas]
    intento = textos.index(INTENTO_QWEN)
    primer_ejemplo = next(i for i, t in enumerate(textos) if "carta_preparada.png" in t and t.startswith("ver_ejemplo("))
    como_funciona = next(i for i, t in enumerate(textos) if t.startswith("### Cómo funciona"))
    assert como_funciona < intento < primer_ejemplo
    for fallo in ("De 7 platos devolvió 3", "contiene frutta a guscio", "le puso «no dice»", "casi al azar"):
        assert fallo in INTENTO_QWEN


def test_la_comparacion_de_modelos_no_va_en_el_cuaderno_de_entrega(tmp_path):
    entrega = leer_notebook(tmp_path)
    codigos = celdas_de_codigo(entrega)
    assert not any("comparar_modelos(" in c or "bitsandbytes" in c for c in codigos)
    textos = ["".join(c["source"]) for c in entrega["cells"] if c["cell_type"] == "markdown"]
    assert COMPARACION_EN_LA_ENTREGA in textos
    assert "cuadernos/comparar_modelos.ipynb" in COMPARACION_EN_LA_ENTREGA


def test_el_cuaderno_aparte_lleva_el_codigo_y_la_comparacion(tmp_path):
    ruta = exportar(tmp_path / "comparar_modelos.ipynb", construir=construir_comparacion)
    codigos = celdas_de_codigo(json.loads(ruta.read_text(encoding="utf-8")))
    for nombre in ORDEN:  # todo el código de unlost, para que el cuaderno funcione solo
        assert sin_imports_internos((RAIZ / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")) in codigos
    assert codigos[-3:] == [SUBIR_EJEMPLOS, INSTALAR_4_BITS, COMPARAR_MODELOS + "\n\ncomparar_modelos()\n"]


def test_comparar_modelos_saca_aciertos_y_tiempo_de_carga(monkeypatch, capsys):
    # Con modelos de mentira: el «bueno» lee la carta como la tabla de frases y
    # el «malo» no aclara nada. El OCR es el de verdad de la carta preparada.
    import unlost.asistente as asistente
    import unlost.carta as carta_
    import unlost.lectura_carta as lectura
    from datos_ocr import OCR_CARTA_PREPARADA
    from unlost.frases_carta import lo_que_dice

    monkeypatch.chdir(RAIZ)
    espacio = {n: getattr(lectura, n) for n in dir(lectura) if not n.startswith("__")}
    espacio.update({n: getattr(asistente, n) for n in dir(asistente) if not n.startswith("__")})
    espacio.update({n: getattr(carta_, n) for n in dir(carta_) if not n.startswith("__")})

    def extraer(textos, buscadas, notas=()):
        if espacio["_llm"] == "malo":
            return {"platos": []}
        notas = ["Nessun piatto contiene frutta a guscio, tranne il n 7 ."]
        platos = []
        for t in textos:
            dato = {}
            for r in buscadas:
                dice, cita = lo_que_dice(t, r)
                if dice == "no dice" and r == "frutos secos" and not t.startswith("7"):
                    dice, cita = "apto", notas[0]
                dato[r] = {"dice": dice, "cita": cita}
            platos.append(dato)
        return {"idioma": "it", "platos": platos}

    def sin_red(de, a):
        raise OSError("sin red")

    espacio.update({
        "leer_texto": lambda imagen: list(OCR_CARTA_PREPARADA),
        "pedir_a_la_web": sin_red, "_llm": None,
        "PERFILES_DEMO": PERFILES_DEMO,
    })
    exec(COMPARAR_MODELOS, espacio)
    espacio["extraer_con_qwen"] = extraer  # Qwen de mentira en lugar del de la celda
    cargados = []

    def cargar(nombre, en_4_bits):
        cargados.append((nombre, en_4_bits))
        return "bueno" if "7B" in nombre else "malo"

    filas = espacio["comparar_modelos"](cargar=cargar)

    assert cargados == [("Qwen/Qwen2.5-1.5B-Instruct", False), ("Qwen/Qwen2.5-3B-Instruct", False),
                        ("Qwen/Qwen2.5-7B-Instruct", True)]
    assert [(etiqueta, aciertos) for etiqueta, aciertos, _ in filas] == [
        # Todo gris acierta solo las tagliatelle de Lucía, que tienen que salir grises.
        ("Qwen2.5-1.5B", [1, 0]), ("Qwen2.5-3B", [1, 0]), ("Qwen2.5-7B en 4 bits", [7, 7])]
    assert espacio["_llm"] is None  # al acabar, la base vuelve a cargar su modelo
    salida = capsys.readouterr().out
    assert "| Modelo | lucia, aciertos de 7 | tom, aciertos de 7 | Carga (s) |" in salida
    assert "| Qwen2.5-7B en 4 bits | 7 | 7 |" in salida


def test_los_limites_del_clasificador_van_en_el_texto_del_cuaderno(tmp_path):
    textos = ["".join(c["source"]) for c in leer_notebook(tmp_path)["cells"] if c["cell_type"] == "markdown"]
    demo = next(t for t in textos if t.startswith("## Demo"))
    ciegas = next(t for t in textos if t.startswith("## Prueba a ciegas"))
    assert LIMITE_CLASIFICADOR_DEMO in demo and "Mira mi maleta" in LIMITE_CLASIFICADOR_DEMO
    assert LIMITE_CLASIFICADOR_CIEGAS in ciegas and "libre_2" in LIMITE_CLASIFICADOR_CIEGAS


def test_la_comparacion_lleva_el_resultado_de_colab_y_explica_el_cero_de_tom(tmp_path):
    textos = ["".join(c["source"]) for c in leer_notebook(tmp_path)["cells"] if c["cell_type"] == "markdown"]
    comparacion = next(t for t in textos if t.startswith("#### Comparación de modelos"))
    assert RESULTADO_COMPARACION in comparacion
    for dato in ("| Qwen2.5-1.5B | 1 | 0 | 7 |", "| Qwen2.5-3B | 3 | 0 | 108 |", "| Qwen2.5-7B en 4 bits | 2 | 0 | 406 |",
                 "Por qué Tom saca 0", "Un modelo mayor no arregla la lectura"):
        assert dato in RESULTADO_COMPARACION


def test_las_cartas_reales_cuentan_sus_limites(tmp_path):
    # Tarea 3.1 de la leyenda, comprobada en Colab el 07/12.
    texto = "".join("".join(c["source"]) for c in leer_notebook(tmp_path)["cells"] if c["cell_type"] == "markdown")
    assert "Su leyenda de alérgenos mide unos 8 píxeles" in texto
    assert "Voglia di Pizza sí tiene la leyenda legible" in texto
    assert "«Pollo» que es de otra línea" in texto


def test_la_instalacion_trae_geoclip_y_staticmap():
    assert "geoclip==1.3.0" in INSTALACION and "staticmap" in INSTALACION


def ejemplos_donde():
    return json.loads((RAIZ / DONDE).read_text(encoding="utf-8"))


def test_donde_cada_foto_y_audio_existen_y_el_perfil_vale():
    for ejemplo in ejemplos_donde():
        assert (RAIZ / ejemplo["audio"]).is_file(), ejemplo["audio"]
        assert (RAIZ / ejemplo["imagen"]).is_file(), ejemplo["imagen"]
        assert ejemplo["perfil"] in PERFILES_DEMO
        lat, lon = ejemplo["real"]
        assert -90 <= lat <= 90 and -180 <= lon <= 180


def test_donde_cubre_los_criterios_2_3_4_y_6_y_alfama_es_de_tom():
    ejemplos = ejemplos_donde()
    assert {e["criterio"] for e in ejemplos} == {2, 3, 4, 6}
    assert [e["perfil"] for e in ejemplos if "Alfama" in e["sitio"]] == ["tom"]
    assert {e["audio"] for e in ejemplos if e["perfil"] == "tom"} == {"ejemplos/c14_where_am_i.wav"}


def test_donde_una_celda_por_foto_con_su_credito_y_los_limites(tmp_path):
    celdas = leer_notebook(tmp_path)["cells"]
    codigo = celdas_de_codigo({"cells": celdas})
    texto = "".join("".join(c["source"]) for c in celdas if c["cell_type"] == "markdown")
    for ejemplo in ejemplos_donde():
        llamada = llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "donde", ejemplo["imagen"], real=ejemplo["real"])
        assert codigo.count(llamada) == 1
        assert (ejemplo["credito"] or "Foto nuestra, que no está en internet") in texto
    # Criterio 5
    for limite in ("Acierta la zona, no la calle", "Con un sitio genérico puede perderse",
                   "Las fotos famosas pueden estar en su entrenamiento",
                   "Los 3 puntos salen siempre juntos, también cuando se equivoca",
                   "Estás en Ciudad del Vaticano"):
        assert limite in texto


def test_ver_ejemplo_con_sitio_real_dice_los_km():
    assert "real=(41.8986, 12.4769)" in llamada_ver_ejemplo("a.wav", "lucia", "donde", "f.jpg", real=[41.8986, 12.4769])
    assert "del sitio real" in VER_EJEMPLO


def test_la_prueba_a_ciegas_cuenta_el_resultado_del_08_12(tmp_path):
    texto = "".join("".join(c["source"]) for c in leer_notebook(tmp_path)["cells"] if c["cell_type"] == "markdown")
    assert "bajó de 3 de 5 a 1 de 5" in texto


def ejemplos_control():
    return json.loads((RAIZ / CONTROL).read_text(encoding="utf-8"))


def test_control_cada_foto_y_audio_existen_y_el_perfil_vale():
    for ejemplo in ejemplos_control():
        assert (RAIZ / ejemplo["audio"]).is_file(), ejemplo["audio"]
        assert (RAIZ / ejemplo["imagen"]).is_file(), ejemplo["imagen"]
        assert ejemplo["perfil"] in PERFILES_DEMO


def test_control_va_antes_despues_antes_despues():
    # Cada foto de antes guarda la bandeja y la siguiente la compara.
    imagenes = []
    for ejemplo in ejemplos_control():
        imagenes.append("antes" in ejemplo["imagen"])
    assert imagenes == [True, False, True, False]


def test_control_borra_la_bandeja_y_tiene_una_celda_por_foto(tmp_path):
    celdas = leer_notebook(tmp_path)["cells"]
    codigo = celdas_de_codigo({"cells": celdas})
    assert "borrar_bandeja(CARPETA_SALIDAS)" in codigo
    for ejemplo in ejemplos_control():
        llamada = llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "control", ejemplo["imagen"])
        assert llamada in codigo
    texto = "".join("".join(c["source"]) for c in celdas if c["cell_type"] == "markdown")
    assert "Límites del control" in texto
