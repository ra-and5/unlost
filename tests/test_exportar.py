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
    assert ids(notebook) == ["portada", "historia", "indice", "preparacion", "codigo", "base", "carta", "donde",
                             "control", "resumen", "profundizar"]
    assert not any("Anexo" in t for t in textos(notebook))


def test_la_portada_lleva_el_diagrama_dentro(tmp_path):
    portada = leer_notebook(tmp_path)["cells"][0]
    assert "(attachment:diagrama.jpg)" in "".join(portada["source"])
    assert set(portada["attachments"]["diagrama.jpg"]) == {"image/jpeg"}


def test_la_historia_cuenta_lo_que_descartamos():
    for idea in ("¿por dónde voy?", "¿me están timando?", "haz la maleta", "el álbum del viaje", "Fuera la cinta"):
        assert idea in general.HISTORIA


def test_cada_enlace_salta_a_una_celda_que_existe(tmp_path):
    notebook = leer_notebook(tmp_path)
    destinos = set(re.findall(r"\]\(#scrollTo=([\w-]+)\)", "\n".join(textos(notebook))))
    assert destinos and destinos <= set(ids(notebook))
    assert {"historia", "preparacion", "codigo", "resumen", "profundizar"} | {p.ANCLA for p in PIEZAS} <= destinos
    assert "<a id=" not in "\n".join(textos(notebook))


def test_ningun_id_se_repite(tmp_path):
    todos = ids(leer_notebook(tmp_path))
    assert len(todos) == len(set(todos))


def test_el_codigo_va_plegado(tmp_path):
    for celda in leer_notebook(tmp_path)["cells"]:
        texto = "".join(celda["source"])
        if celda["cell_type"] == "code" and not texto.startswith("ver_"):
            assert texto.startswith("#@title ") and celda["metadata"]["cellView"] == "form", texto[:60]


def test_para_profundizar_enlaza_las_evidencias():
    texto = general.para_profundizar()
    for nombre in ("1-base", "2-carta", "3-donde", "4-control"):
        assert f"github.com/ra-and5/unlost/blob/main/evidencias/{nombre}.ipynb" in texto
        assert f"colab.research.google.com/github/ra-and5/unlost/blob/main/evidencias/{nombre}.ipynb" in texto
    assert "### La T4, memoria y tiempos" in texto and "### Cómo trabajamos" in texto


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


def test_lleva_todos_los_ejemplos_menos_rione_13_con_lucia(tmp_path):
    codigo = codigos(leer_notebook(tmp_path))
    tarjetas = [c for c in codigo if c.startswith("ver_ejemplo(")]
    (medir,) = [c for c in codigo if c.startswith("medir_base(")]
    sin_tarjeta = [l for l in medir.splitlines() if l.startswith("    (")]
    total = (len(leer(base.EJEMPLOS)) + len(leer(base.LIBRES)) + len(leer(donde.DONDE)) + len(leer(control.CONTROL))
             + sum(len(v) if isinstance(v, list) else 1 for v in leer(carta.CARTA).values()))
    assert len(tarjetas) + len(sin_tarjeta) == total - 1
    assert sum("carta_rione_13.jpg" in t for t in tarjetas) == 1


def test_la_comparacion_de_modelos_no_se_ejecuta_en_la_entrega(tmp_path):
    codigo = codigos(leer_notebook(tmp_path))
    assert not any("comparar_modelos(" in c or "bitsandbytes" in c for c in codigo)
    assert "cuadernos/comparar_modelos.ipynb" in carta.COMPARACION_EN_LA_ENTREGA


def test_el_resumen_dice_que_decide_el_modelo_y_que_el_codigo():
    for dato in ("0,7", "1169/2011", "25 km", "0,45", "0,35", "«típico de…»", "registro.jsonl"):
        assert dato in general.RESUMEN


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


def test_easyocr_solo_sale_en_la_historia(tmp_path):
    historia = [carta.INTENTO_QWEN, carta.LECTURA_CON_QWEN_VL, carta.LINEA_DE_TIEMPO, carta.COMO_LLEGAMOS]
    fuera = [t[:60] for t in textos(leer_notebook(tmp_path))
             if "easyocr" in t.lower() and not any(h in t for h in historia)]
    assert all(t.startswith("#### Problemas") for t in fuera)
    assert "Qwen3-VL" in carta.LECTURA_CON_QWEN_VL and "1169/2011" in carta.LECTURA_CON_QWEN_VL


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


def test_donde_lleva_el_credito_de_cada_foto_y_los_limites(tmp_path):
    texto = "\n".join(textos(leer_notebook(tmp_path)))
    for ejemplo in leer(donde.DONDE):
        assert (ejemplo["credito"] or "Foto nuestra, que no está en internet") in texto
    # Criterio 5
    for limite in ("Acierta la zona, no la calle", "Con un sitio genérico puede perderse",
                   "Las fotos famosas pueden estar en su entrenamiento",
                   "Los 3 puntos salen siempre juntos, también cuando se equivoca",
                   "Estás en Ciudad del Vaticano"):
        assert limite in texto


# El control

def test_control_va_antes_despues_antes_despues():
    # Cada foto de antes guarda la bandeja y la siguiente la compara.
    assert ["antes" in e["imagen"] for e in leer(control.CONTROL)] == [True, False, True, False]


def test_control_lleva_sus_limites():
    assert "Límites del control" in control.CONTROL_LIMITES
