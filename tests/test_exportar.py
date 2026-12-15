import json
import re

from exportar_notebook import PIEZAS, SALIDA, construir_notebook, exportar
from partes import base, carta, comun, control, donde, general
from partes.comun import ORDEN, RAIZ, sin_imports_internos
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
    assert ids(notebook) == ["portada", "historia", "arquitectura", "hecho", "preparacion", "codigo", "base", "carta",
                             "donde", "control"]
    assert not any("Anexo" in t for t in textos(notebook))


def test_la_portada_es_como_la_del_cuaderno_de_la_asignatura(tmp_path):
    portada, historia, arquitectura, hecho = textos(leer_notebook(tmp_path))[:4]
    assert portada.startswith("# ")
    assert "- **Entrada:**" in portada and "- **Salida:**" in portada
    assert historia.startswith("## 1. Evolución del proyecto")
    assert len([l for l in historia.splitlines() if l.startswith("- **")]) == 9
    assert "![La arquitectura de Unlost](data:image/jpeg;base64," in arquitectura
    assert "![Cómo trabajamos con OpenSpec](data:image/jpeg;base64," in hecho


def test_las_frases_del_profesor_van_sin_comillas(tmp_path):
    # No son literales: se cuentan, no se citan.
    historia = textos(leer_notebook(tmp_path))[1]
    assert "«" not in historia and "»" not in historia


def test_como_esta_hecho_enlaza_los_cuatro_cuadernos_de_evidencias(tmp_path):
    hecho = textos(leer_notebook(tmp_path))[3]
    for numero, pieza in enumerate(PIEZAS, start=1):
        assert comun.enlace_evidencia(f"{numero}-{pieza.ANCLA}") in hecho
    assert f"[GitHub]({comun.REPO})" in hecho
    assert f"{len(ORDEN)} archivos `.py`" in hecho


def test_ninguna_celda_lleva_adjuntos(tmp_path):
    # Colab los pierde al abrir el cuaderno desde GitHub: las imágenes van en base64 dentro del texto.
    notebook = leer_notebook(tmp_path)
    assert not any("attachments" in c for c in notebook["cells"])
    assert "attachment:" not in "\n".join(textos(notebook))


def test_el_texto_tiene_entre_600_y_1400_palabras(tmp_path):
    palabras = 0
    for celda in leer_notebook(tmp_path)["cells"]:
        if celda["cell_type"] == "markdown":
            texto = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", "".join(celda["source"]))
            texto = re.sub(r"\]\([^)]+\)", "]", texto)
            palabras += len([p for p in texto.split() if re.search(r"\w", p)])
    assert 600 <= palabras <= 1400, palabras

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
    antes = {r: r.read_bytes() for r in evidencias.rglob("*")} if evidencias.exists() else {}
    exportar(tmp_path / "unlost.ipynb")
    despues = {r: r.read_bytes() for r in evidencias.rglob("*")} if evidencias.exists() else {}
    assert antes == despues


def test_el_codigo_es_el_del_repo_y_va_entero(tmp_path):
    codigo = codigos(leer_notebook(tmp_path))
    for nombre in ORDEN:
        original = (RAIZ / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        assert codigo.count(sin_imports_internos(original)) == 1


def test_instala_y_pide_lo_de_todas_las_partes_antes_del_primer_ejemplo(tmp_path):
    codigo = codigos(leer_notebook(tmp_path))
    # La primera pide el token de SD 3.5, que dibuja el plato de la carta.
    assert codigo.pop(0) == comun.COMPROBAR_TOKEN
    assert codigo[0] == comun.instalacion(["diffusers", "geoclip==1.3.0", "staticmap==0.5.7"])
    assert codigo[1] == comun.subir_ejemplos([a for p in PIEZAS for a in p.archivos(RAIZ)])
    primer_ejemplo = next(i for i, c in enumerate(codigo) if c.startswith("ver_ejemplo("))
    assert primer_ejemplo > 2
    assert "easyocr" not in codigo[0]


def test_la_comparacion_de_modelos_no_se_ejecuta_en_la_entrega(tmp_path):
    codigo = codigos(leer_notebook(tmp_path))
    assert not any("comparar_modelos(" in c or "bitsandbytes" in c for c in codigo)
    assert "cuadernos/comparar_modelos.ipynb" in carta.COMPARACION_EN_LA_ENTREGA


def test_el_repo_tiene_el_cuaderno_de_entrega_al_dia():
    # Si falla, falta ejecutar python scripts/exportar_notebook.py.
    assert json.loads(SALIDA.read_text(encoding="utf-8")) == construir_notebook()


# Los ejemplos de la base

def test_hay_un_ejemplo_por_criterio_del_1_al_7_y_el_10():
    # El 8 (registro) y el 9 (voz) se ven en todos los ejemplos.
    assert {e["criterio"] for e in leer(base.EJEMPLOS)} == set(range(1, 8)) | {10}


def test_cada_funcionalidad_tiene_su_ejemplo():
    assert {e["esperado"] for e in leer(base.EJEMPLOS)} >= {"carta", "control", "donde", "ninguna"}


def test_ya_no_quedan_ejemplos_del_timo():
    for ejemplo in leer(base.EJEMPLOS):
        assert "timando" not in ejemplo["audio"] and "pagando" not in ejemplo["audio"]
    audios = {p.name for p in (RAIZ / "ejemplos").glob("*.wav")}
    assert not audios & {"c2_me_estan_timando.wav", "c2_pagando_de_mas.wav", "c6_merece_la_pena.wav"}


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


def test_la_prueba_a_ciegas_cuenta_el_resultado_del_08_12():
    assert "bajó de 3 de 5 a 1 de 5" in base.LIMITE_CLASIFICADOR_CIEGAS
    assert "libre_2" in base.LIMITE_CLASIFICADOR_CIEGAS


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


def test_los_limites_de_la_carta_con_qwen3_vl():
    for dato in ("36 de 49", "La gialla", "el 8", "Napoli", "«4pz»", "camarero", "Lucía comería carne",
                 "otro orden", "6 de 7", "Carciofi alla giudia", "«(9)»", "55 platos", "108 s"):
        assert dato in carta.LIMITES_CARTA


def test_el_intento_con_qwen_cuenta_sus_fallos():
    for fallo in ("De 7 platos devolvió 3", "contiene frutta a guscio", "le puso «no dice»", "casi al azar"):
        assert fallo in carta.INTENTO_QWEN


def test_la_comparacion_lleva_el_resultado_de_colab_y_explica_el_cero_de_tom():
    for dato in ("| Qwen2.5-1.5B | 1 | 0 | 7 |", "| Qwen2.5-3B | 3 | 0 | 108 |", "| Qwen2.5-7B en 4 bits | 2 | 0 | 406 |",
                 "Por qué Tom saca 0", "Un modelo mayor no arregla la lectura"):
        assert dato in carta.RESULTADO_COMPARACION
    assert carta.RESULTADO_COMPARACION in carta.COMPARACION_EN_LA_ENTREGA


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


def test_control_lleva_sus_limites():
    assert "Límites del control" in control.CONTROL_LIMITES
