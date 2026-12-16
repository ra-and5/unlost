import json

from exportar_notebook import PIEZAS, SALIDA, construir_notebook, exportar
from partes import base, carta, comun, control, donde
from partes.comun import ORDEN, RAIZ
from unlost.clasificador import OPCIONES
from unlost.perfil import PERFILES_DEMO


def leer_notebook(tmp_path):
    ruta = exportar(tmp_path / "unlost.ipynb")
    return json.loads(ruta.read_text(encoding="utf-8"))


def textos(notebook):
    return ["".join(c["source"]) for c in notebook["cells"]]


def codigos(notebook):
    return [comun.sin_titulo("".join(c["source"])) for c in notebook["cells"] if c["cell_type"] == "code"]


def ids(notebook):
    return [c["metadata"]["id"] for c in notebook["cells"] if "id" in c["metadata"]]


def leer(ruta):
    return json.loads((RAIZ / ruta).read_text(encoding="utf-8"))


# El cuaderno de entrega

def test_es_un_notebook_valido_con_gpu(tmp_path):
    notebook = leer_notebook(tmp_path)
    assert notebook["nbformat"] == 4
    assert notebook["metadata"]["accelerator"] == "GPU"
    for celda in notebook["cells"]:
        assert celda["cell_type"] in ("markdown", "code")
        assert isinstance(celda["source"], list)


def test_las_partes_van_en_orden_y_sin_anexos(tmp_path):
    notebook = leer_notebook(tmp_path)
    assert ids(notebook) == ["portada", "mapa", "historia", "arquitectura", "hecho", "preparacion", "codigo", "base", "carta",
                             "donde", "control", "conclusiones"]
    assert not any("Anexo" in t for t in textos(notebook))


def test_la_portada_es_como_la_del_cuaderno_de_la_asignatura(tmp_path):
    portada, mapa, historia, arquitectura, hecho = textos(leer_notebook(tmp_path))[:5]
    assert portada.startswith("# ")
    assert "- **Entrada:**" in portada and "- **Salida:**" in portada
    assert mapa.startswith("## Mapa del cuaderno")
    assert historia.startswith("## 1. Evolución del proyecto")
    assert len([l for l in historia.splitlines() if l.startswith("- **")]) == 9
    assert "![La arquitectura de Unlost](data:image/jpeg;base64," in arquitectura
    assert "![Cómo trabajamos con OpenSpec](data:image/jpeg;base64," in hecho


def test_como_esta_hecho_enlaza_los_cuatro_cuadernos_de_evidencias(tmp_path):
    hecho = textos(leer_notebook(tmp_path))[4]
    for numero, pieza in enumerate(PIEZAS, start=1):
        assert comun.enlace_evidencia(f"{numero}-{pieza.ANCLA}") in hecho
    assert f"[GitHub]({comun.REPO})" in hecho
    assert f"{len(ORDEN)} archivos `.py`" in hecho


def test_el_mapa_enlaza_cada_seccion_y_cuenta_bien_sus_celdas_de_codigo(tmp_path):
    # Si se añade o se quita un ejemplo, el mapa tiene que decirlo.
    celdas = leer_notebook(tmp_path)["cells"]
    mapa = "".join(celdas[1]["source"])
    secciones = [i for i, c in enumerate(celdas) if "id" in c["metadata"]] + [len(celdas)]
    de_codigo = {celdas[i]["metadata"]["id"]: sum(c["cell_type"] == "code" for c in celdas[i:j])
                 for i, j in zip(secciones, secciones[1:])}
    filas = [f for f in mapa.splitlines() if "](#scrollTo=" in f]
    assert len(filas) == 8
    for fila in filas:
        destino = fila.split("(#scrollTo=")[1].split(")")[0]
        celdas_dicho = fila.split(" | ")[2]
        esperadas = sum(de_codigo[d] for d in de_codigo if d == destino or (destino == "historia" and d in ("arquitectura", "hecho")))
        assert celdas_dicho == "Ninguna" if esperadas == 0 else celdas_dicho.startswith(f"{esperadas}:"), fila


def test_ninguna_celda_lleva_adjuntos(tmp_path):
    # Colab los pierde al abrir el cuaderno desde GitHub: las imágenes van en base64 dentro del texto.
    notebook = leer_notebook(tmp_path)
    assert not any("attachments" in c for c in notebook["cells"])
    assert "attachment:" not in "\n".join(textos(notebook))


def test_cada_parte_cuenta_alternativas_metricas_y_limites(tmp_path):
    # El cuaderno de entrega se sostiene solo: lo que se evalúa no puede quedarse en los enlaces.
    texto = "\n".join(textos(leer_notebook(tmp_path)))
    for titulo in ("### Alternativas evaluadas", "### Métricas", "### Límites"):
        assert texto.count(titulo) == 4, titulo
    assert "**Generalización.**" in texto and "## 10. Conclusiones" in texto

def test_ningun_id_se_repite(tmp_path):
    todos = ids(leer_notebook(tmp_path))
    assert len(todos) == len(set(todos))


def test_el_codigo_va_plegado(tmp_path):
    for celda in leer_notebook(tmp_path)["cells"]:
        texto = "".join(celda["source"])
        if celda["cell_type"] == "code" and not texto.startswith("ver_"):
            assert texto.startswith("#@title ") and celda["metadata"]["cellView"] == "form", texto[:60]


def test_exportar_no_toca_las_evidencias(tmp_path):
    evidencias = RAIZ / "evidencias"
    antes = {r: r.read_bytes() for r in evidencias.rglob("*") if r.is_file()} if evidencias.exists() else {}
    exportar(tmp_path / "unlost.ipynb")
    despues = {r: r.read_bytes() for r in evidencias.rglob("*") if r.is_file()} if evidencias.exists() else {}
    assert antes == despues


def test_instala_y_pide_lo_de_todas_las_partes_antes_del_primer_ejemplo(tmp_path):
    codigo = codigos(leer_notebook(tmp_path))
    # La primera pide el token de SD 3.5, que dibuja el plato de la carta.
    assert codigo.pop(0) == comun.COMPROBAR_TOKEN
    assert codigo[0] == comun.instalacion(["diffusers", "geoclip==1.3.0", "staticmap==0.5.7"])
    assert codigo[1] == comun.subir_ejemplos([a for p in PIEZAS for a in p.archivos(RAIZ)])
    primer_ejemplo = next(i for i, c in enumerate(codigo) if c.startswith("ver_ejemplo("))
    assert primer_ejemplo > 2
    assert "easyocr" not in codigo[0]


def sin_ejecutar(notebook):
    """El cuaderno sin lo que añade Colab al ejecutarlo (salidas y metadatos)."""
    for celda in notebook["cells"]:
        if celda["cell_type"] == "code":
            celda["outputs"], celda["execution_count"] = [], None
    for clave in ("colab", "widgets"):
        notebook["metadata"].pop(clave, None)
    return notebook


def test_el_repo_tiene_el_cuaderno_de_entrega_al_dia():
    # Si falla, falta ejecutar python scripts/exportar_notebook.py.
    # El del repo es el ejecutado en Colab, así que se comparan sin las salidas.
    assert sin_ejecutar(json.loads(SALIDA.read_text(encoding="utf-8"))) == construir_notebook()


# Los ejemplos de la base

def test_hay_un_ejemplo_por_criterio_del_1_al_7_y_el_10():
    # El 8 (registro) y el 9 (voz) se ven en todos los ejemplos.
    assert {e["criterio"] for e in leer(base.EJEMPLOS)} == set(range(1, 8)) | {10}


def test_cada_funcionalidad_tiene_su_ejemplo():
    assert {e["esperado"] for e in leer(base.EJEMPLOS)} >= {"carta", "control", "donde", "ninguna"}


def test_criterios_2_y_6_de_la_maleta_son_ninguna():
    # La cinta salió el 10/12, tras la S3.
    for criterio, frase in ((2, "¿Ya sale mi maleta?"), (6, "Mira mi maleta")):
        (ejemplo,) = [e for e in leer(base.EJEMPLOS) if e["criterio"] == criterio]
        assert ejemplo["frase"] == frase
        assert ejemplo["esperado"] == "ninguna"
    assert "Mira mi maleta" in base.NOTA_CLASIFICADOR_DEMO


def test_cada_ejemplo_tiene_perfil_y_eleccion_validos():
    for ejemplo in leer(base.EJEMPLOS):
        assert ejemplo["perfil"] in PERFILES_DEMO
        assert ejemplo["esperado"] in OPCIONES + ("duda",)
        assert ejemplo["audio"].startswith("ejemplos/")


def test_los_libres_no_dan_la_frase_y_son_validos():
    for libre in leer(base.LIBRES):
        assert "frase" not in libre
        assert libre["perfil"] in PERFILES_DEMO
        assert libre["esperado"] in OPCIONES + ("duda",)


def test_la_prueba_a_ciegas_usa_las_opciones_nuevas():
    # Supuesto 4 del design. «Me están choriendo» ya no tiene funcionalidad, y
    # libre_5, «¿Está bien el precio que me cobra por este plato?», es de la
    # carta ahora que no existe el timo. libre_3 pide preparar la maleta, y
    # desde que el control sustituye a preparar lo correcto es ninguna.
    assert [l["esperado"] for l in leer(base.LIBRES)] == ["carta", "ninguna", "ninguna", "ninguna", "carta"]


# La carta

def test_como_funciona_con_la_carta_preparada_y_los_colores_decididos():
    lucia, tom = leer(carta.CARTA)["como_funciona"]
    assert lucia["imagen"] == tom["imagen"] == "ejemplos/2-carta/carta_preparada.png"
    assert (lucia["perfil"], lucia["audio"]) == ("lucia", "ejemplos/2-carta/c11_que_puedo_pedir.wav")
    assert (tom["perfil"], tom["audio"]) == ("tom", "ejemplos/2-carta/c12_what_can_i_order.wav")
    # Lo que decidió el autor, plato a plato. El 09/12 las tagliatelle, sin números de
    # alérgenos, pasan a gris también para Tom (carta-qwen-vl).
    assert [c for _, c in lucia["esperado"]] == ["verde", "verde", "gris", "rojo", "amarillo", "rojo", "rojo"]
    assert [c for _, c in tom["esperado"]] == ["verde", "verde", "gris", "verde", "amarillo", "amarillo", "rojo"]


def test_las_cartas_reales_de_roma_y_el_cartel():
    c = leer(carta.CARTA)
    assert [(r["imagen"], r["perfil"]) for r in c["cartas_reales"]] == [
        ("ejemplos/2-carta/carta_rione_13.jpg", "lucia"), ("ejemplos/2-carta/carta_rione_13.jpg", "tom"),
        ("ejemplos/2-carta/carta_da_enzo.jpg", "lucia"), ("ejemplos/2-carta/carta_voglia_di_pizza.jpg", "lucia"),
        ("ejemplos/2-carta/carta_mama_eat.jpg", "lucia"),
    ]
    assert c["cartas_reales"][1]["audio"] == "ejemplos/2-carta/c12_what_can_i_order.wav"
    assert c["cartel"]["criterio"] == 9
    assert c["cartel"]["imagen"] == "ejemplos/2-carta/cartel_metro_roma.jpg"
    assert c["cartel"]["audio"] == "ejemplos/2-carta/c13_que_puedo_pedir_cartel.wav"


# ¿Dónde estoy?

def test_donde_cada_foto_tiene_sitio_real_valido():
    for ejemplo in leer(donde.DONDE):
        lat, lon = ejemplo["real"]
        assert -90 <= lat <= 90 and -180 <= lon <= 180
        assert ejemplo["perfil"] in PERFILES_DEMO


def test_donde_cubre_los_criterios_2_3_4_y_6_y_alfama_es_de_tom():
    ejemplos = leer(donde.DONDE)
    assert {e["criterio"] for e in ejemplos} == {2, 3, 4, 6}
    assert [e["perfil"] for e in ejemplos if "Alfama" in e["sitio"]] == ["tom"]
    assert {e["audio"] for e in ejemplos if e["perfil"] == "tom"} == {"ejemplos/3-donde/c14_where_am_i.wav"}


def test_control_va_antes_despues_antes_despues():
    # Cada foto de antes guarda la bandeja y la siguiente la compara.
    assert ["antes" in e["imagen"] for e in leer(control.CONTROL)] == [True, False, True, False]


