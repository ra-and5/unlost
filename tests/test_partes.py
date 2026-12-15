import json
import re

import pytest

from partes import base, carta, comun, control, donde
from partes.comun import RAIZ

PIEZAS = [base, carta, donde, control]


def textos(celdas):
    return ["".join(c["source"]) for c in celdas]


def ejemplos_de(celdas):
    codigos = [comun.sin_titulo(t) for c, t in zip(celdas, textos(celdas)) if c["cell_type"] == "code"]
    return [t for t in codigos if t.startswith("ver_ejemplo(")]


@pytest.mark.parametrize("pieza", PIEZAS)
def test_cada_pieza_tiene_la_misma_forma(pieza):
    assert pieza.TITULO and pieza.ANCLA and pieza.ANEXO
    assert isinstance(pieza.PAQUETES, list)
    assert isinstance(pieza.GPU, bool)


def test_las_anclas_y_las_letras_no_se_repiten():
    assert len({p.ANCLA for p in PIEZAS}) == len(PIEZAS)
    assert [p.ANEXO for p in PIEZAS] == ["A", "B", "C", "D"]


@pytest.mark.parametrize("pieza", PIEZAS)
def test_los_archivos_de_cada_pieza_existen(pieza):
    for nombre in pieza.archivos(RAIZ):
        assert (RAIZ / "ejemplos" / nombre).is_file(), nombre


def test_todos_los_ejemplos_salen_en_alguna_pieza():
    usados = set().union(*(p.archivos(RAIZ) for p in PIEZAS))
    en_la_carpeta = {r.relative_to(RAIZ / "ejemplos").as_posix() for r in (RAIZ / "ejemplos").rglob("*")
                     if r.suffix in (".wav", ".jpg", ".png", ".mp4")}
    assert en_la_carpeta == usados


@pytest.mark.parametrize("numero,pieza", list(enumerate(PIEZAS, start=1)))
def test_cada_pieza_usa_solo_la_carpeta_de_su_cuaderno(numero, pieza):
    # Así en Colab se sube una sola carpeta, con Ctrl+A.
    assert pieza.CARPETA == f"{numero}-{pieza.ANCLA}"
    assert all(nombre.startswith(pieza.CARPETA + "/") for nombre in pieza.archivos(RAIZ))


def test_los_audios_que_usan_dos_cuadernos_son_copias_identicas():
    por_nombre = {}
    for ruta in (RAIZ / "ejemplos").rglob("*.*"):
        if ruta.parent != RAIZ / "ejemplos":
            por_nombre.setdefault(ruta.name, []).append(ruta.read_bytes())
    repetidos = {n: copias for n, copias in por_nombre.items() if len(copias) > 1}
    assert len(repetidos) == 5
    assert all(len(set(copias)) == 1 for copias in repetidos.values())


def leer(ruta):
    return json.loads((RAIZ / ruta).read_text(encoding="utf-8"))


def test_la_base_reparte_los_criterios_sin_repetir_y_la_prueba_a_ciegas_va_al_anexo():
    principal = ejemplos_de(base.principal(RAIZ))
    anexo = ejemplos_de(base.a_fondo(RAIZ))
    assert len(principal) == len(base.PRINCIPALES) == 5
    assert len(principal) + len(anexo) == len(leer(base.EJEMPLOS)) + len(leer(base.LIBRES))
    assert not set(principal) & set(anexo)
    assert all("libre_" in c for c in anexo[-len(leer(base.LIBRES)):])


def test_la_base_enseña_cada_cosa_que_sabe_hacer():
    por_audio = {e["audio"]: e["esperado"] for e in leer(base.EJEMPLOS)}
    assert {por_audio[a] for a in base.PRINCIPALES} == {"carta", "control", "donde", "ninguna"}


def test_la_carta_lleva_la_preparada_y_da_enzo_y_el_resto_al_anexo():
    principal = ejemplos_de(carta.principal(RAIZ))
    anexo = ejemplos_de(carta.a_fondo(RAIZ))
    c = leer(carta.CARTA)
    assert len(principal) == len(c["como_funciona"]) + len(c["plato"]) + 1
    preparada = [p for p in principal if "carta_preparada.png" in p]
    assert len(preparada) == 2 and all("colores=" in p for p in preparada)
    assert "carta_da_enzo.jpg" in principal[-1] and "'lucia'" in principal[-1]
    assert len(anexo) == len(c["cartas_reales"]) - 1 + 1
    assert any("carta_rione_13.jpg" in e for e in anexo)
    assert "cartel_metro_roma.jpg" in anexo[-1]


def test_donde_enseña_lo_nuestro_y_las_demas_al_anexo():
    principal = ejemplos_de(donde.principal(RAIZ))
    anexo = ejemplos_de(donde.a_fondo(RAIZ))
    assert [re.search(r"imagen='([^']+)'", p).group(1) for p in principal] == donde.PRINCIPALES
    assert len(principal) + len(anexo) == len(leer(donde.DONDE))
    assert all("real=" in c for c in principal + anexo)
    assert donde.DONDE_LIMITES in "\n".join(textos(donde.a_fondo(RAIZ)))


def test_el_control_lleva_las_dos_parejas_en_la_principal_y_la_foto_de_antes_borra_la_bandeja():
    celdas = control.principal(RAIZ)
    codigos = [t for c, t in zip(celdas, textos(celdas)) if c["cell_type"] == "code"]
    assert len(codigos) == 4 and not any(c.startswith("borrar_bandeja") for c in codigos)
    assert [("bandeja_nueva=True" in c) for c in codigos] == [True, False, True, False]
    assert ["falta" in codigos[1], "todo" in codigos[3]] == [True, True]
    anexo = control.a_fondo(RAIZ)
    assert all(c["cell_type"] == "markdown" for c in anexo)
    assert control.CONTROL_LIMITES in textos(anexo)[0]


def test_cada_plato_va_justo_despues_de_la_carta_de_quien_lo_pide():
    principal = ejemplos_de(carta.principal(RAIZ))
    assert "carta_preparada.png" in principal[0] and "'lucia'" in principal[0]
    assert "c15_el_uno.wav" in principal[1] and "'lucia'" in principal[1]
    assert "carta_preparada.png" in principal[2] and "'tom'" in principal[2]
    assert "c16_the_second_one.wav" in principal[3] and "'tom'" in principal[3]


def primera_celda_de_codigo(pieza, numero: int) -> str:
    import exportar_notebook

    celdas = exportar_notebook.construir_cuaderno(pieza, numero, RAIZ)["cells"]
    return next(comun.sin_titulo(t) for c, t in zip(celdas, textos(celdas)) if c["cell_type"] == "code")


def test_el_cuaderno_de_la_carta_pide_el_token_antes_que_nada():
    assert primera_celda_de_codigo(carta, 2).startswith("# Pide ya el permiso para leer el secreto HF_TOKEN")
    assert "HF_TOKEN" not in primera_celda_de_codigo(base, 1)


def test_donde_empieza_por_el_panteon_y_la_regla_del_video_va_al_anexo():
    assert donde.PRINCIPALES[0].endswith("donde_panteon.jpg")
    principal = "\n".join(textos(donde.principal(RAIZ)))
    anexo = "\n".join(textos(donde.a_fondo(RAIZ)))
    assert donde.REGLA_VIDEO in anexo and donde.REGLA_VIDEO not in principal
    assert "#scrollTo=anexo-c" in donde.DONDE_INTRO


# La versión de entrega de cada pieza, con el formato del cuaderno de la asignatura

def titulos(celdas):
    return [t.splitlines()[0] for t in textos(celdas)]


@pytest.mark.parametrize("pieza", PIEZAS)
def test_cada_parte_de_la_entrega_va_como_el_cuaderno_de_la_asignatura(pieza):
    # «## N. Qué hace (Modelo)» → los ejemplos → alternativas evaluadas → las métricas y su línea.
    celdas = pieza.entrega(RAIZ)
    assert celdas[0]["metadata"]["id"] == pieza.ANCLA
    assert re.match(r"## \d+\. .+ \(.+\)$", titulos(celdas)[0]), titulos(celdas)[0]
    llegamos = titulos(celdas).index("### Alternativas evaluadas")
    metricas = titulos(celdas).index("### Métricas")
    primer_ejemplo = next(i for i, c in enumerate(celdas) if c["cell_type"] == "code")
    assert primer_ejemplo < llegamos < metricas == len(celdas) - 3
    assert celdas[-2]["cell_type"] == "code" and celdas[-1]["cell_type"] == "markdown"
    assert not any("Anexo" in t for t in textos(celdas))


@pytest.mark.parametrize("pieza", PIEZAS)
def test_las_alternativas_comparan_en_una_tabla_y_enlazan_su_evidencia(pieza):
    texto = next(t for t in textos(pieza.entrega(RAIZ)) if t.startswith("### Alternativas evaluadas"))
    assert "|---|" in texto and "attachment:" not in texto
    assert f"evidencias/{pieza.CARPETA}.ipynb" in texto


@pytest.mark.parametrize("pieza", PIEZAS)
def test_los_ejemplos_de_la_entrega_van_plegados_con_su_titulo(pieza):
    for celda in pieza.entrega(RAIZ):
        if celda["cell_type"] == "code":
            assert "".join(celda["source"]).startswith("#@title ")
            assert celda["metadata"] == {"cellView": "form"}


def test_la_entrega_de_la_base_lleva_cinco_tarjetas_y_mide_las_otras_diez():
    celdas = base.entrega(RAIZ)
    assert len(ejemplos_de(celdas)) == 5
    assert all("frase=" in e for e in ejemplos_de(celdas))
    (medir,) = [t for t in textos(celdas) if "medir_base([" in t]
    filas = [l for l in medir.splitlines() if l.startswith("    (")]
    assert len(filas) == 10 and sum("libre_" in f for f in filas) == 5
    assert all("None)" in f for f in filas if "libre_" in f)  # a ciegas, sin frase
    assert comun.sin_titulo(textos(celdas)[-2]) == "metricas_base('1-base')"


def test_la_entrega_de_la_carta_lleva_lo_que_cuenta_algo_nuevo():
    celdas = carta.entrega(RAIZ)
    ejemplos = ejemplos_de(celdas)
    # La preparada y su plato con Lucía y con Tom, Da Enzo, Rione 13 con Tom y el cartel.
    assert len(ejemplos) == 7
    assert "'tom'" in next(e for e in ejemplos if "carta_rione_13.jpg" in e)
    assert not any("voglia" in e or "mama_eat" in e for e in ejemplos)
    assert all("frase=" in e for e in ejemplos)  # para el WER
    assert any(t.startswith("### 7.1 La carta preparada y el plato (SD 3.5 Medium)") for t in textos(celdas))
    assert comun.sin_titulo(textos(celdas)[-2]) == "metricas_carta('2-carta')"


def test_la_carta_saca_la_frase_de_cada_audio():
    c = leer(carta.CARTA)
    assert carta.frase_de(c, "ejemplos/2-carta/c15_el_uno.wav") == "El 1"
    assert carta.frase_de(c, "ejemplos/2-carta/c11_que_puedo_pedir.wav") == "¿Qué puedo pedir?"


def test_la_entrega_de_donde_mide_las_distancias():
    celdas = donde.entrega(RAIZ)
    imagenes = [re.search(r"imagen='([^']+)'", e).group(1) for e in ejemplos_de(celdas)]
    assert imagenes == donde.PRINCIPALES
    assert all("real=" in e and "sitio=" in e for e in ejemplos_de(celdas))
    assert comun.sin_titulo(textos(celdas)[-2]) == "ver_distancias('3-donde')"


def test_la_entrega_del_control_dice_lo_que_falta_y_mide_las_bandejas():
    celdas = control.entrega(RAIZ)
    ejemplos = ejemplos_de(celdas)
    assert len(ejemplos) == 4
    assert "faltan=['a bunch of keys', 'a car key fob']" in ejemplos[1]
    assert not any("faltan=" in e for e in ejemplos[2:])
    assert comun.sin_titulo(textos(celdas)[-2]) == "metricas_control('4-control')"
