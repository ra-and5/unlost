"""La comparación de lectores de la carta: las medidas sin GPU y el cuaderno al día con su script."""

import json
from pathlib import Path

from comparar_lectura import (CABECERA, INSTRUCCIONES_TEXTO, LECTORES, casar, clave, contar, leer_y_pintar,
                              linea_de_tabla, marcas_de, medir, nombre_de_archivo, texto_del_ocr)
from hacer_comparar_lectura import SALIDA, construir, esperados, precios
from unlost.lectura_carta import INSTRUCCIONES
from unlost.perfil import PERFILES_DEMO

LEIDO = (Path(__file__).parent / "carta_preparada_qwen.json").read_text(encoding="utf-8")
ANCHO, ALTO = 1240, 1754


def respuesta_con(**cambios) -> str:
    """La lectura buena de Qwen3-VL con algún plato cambiado, por nombre."""
    datos = json.loads(LEIDO)
    for plato in datos["platos"]:
        plato.update(cambios.get(plato["nombre"], {}))
    return json.dumps(datos, ensure_ascii=False)


def test_el_repo_tiene_el_cuaderno_de_comparacion_al_dia():
    assert json.loads(SALIDA.read_text(encoding="utf-8")) == construir()


def test_cinco_lectores_tres_con_ocr_y_solo_el_7b_en_4_bits():
    assert len(LECTORES) == 5
    assert [l.con_ocr for l in LECTORES] == [True, True, True, False, False]
    assert [l.nombre for l in LECTORES if l.cuatro_bits] == ["EasyOCR + Qwen2.5-7B (4 bits)"]
    assert LECTORES[-1].modelo == "Qwen/Qwen3-VL-4B-Instruct"


def test_los_de_ocr_reciben_la_misma_pregunta_sobre_el_texto():
    assert "de este texto" in INSTRUCCIONES_TEXTO and "de esta foto" not in INSTRUCCIONES_TEXTO
    assert INSTRUCCIONES_TEXTO.replace("de este texto", "de esta foto") == INSTRUCCIONES


def test_el_texto_del_ocr_lleva_la_caja_de_0_a_1000():
    resultado = [([[124, 175], [620, 175], [620, 210], [124, 210]], "1. Carciofi alla giudia", 0.9)]
    assert texto_del_ocr(resultado, ANCHO, ALTO) == "[100, 100, 500, 120] 1. Carciofi alla giudia"


def test_lo_que_se_sabe_de_la_carta_preparada():
    assert esperados()["lucia"][0] == ("Carciofi alla giudia", "verde")
    assert len(esperados()["tom"]) == 7
    assert precios() == {"Carciofi alla giudia": 9.0, "Tonnarelli cacio e pepe": 12.0, "Tagliatelle ai funghi": 14.0,
                         "Bucatini all'amatriciana": 13.0, "Risotto ai carciofi": 18.0, "Abbacchio alla romana": 32.0,
                         "Tiramisù al pistacchio": 7.0}


def test_los_nombres_casan_sin_numero_tildes_ni_mayusculas():
    assert clave("1. Tiramisù al Pistacchio") == "tiramisu al pistacchio"
    leidos = ["3. TAGLIATELLE AI FUNGHI", "Carciofi alla Giudia", "Pizza margherita"]
    assert casar(leidos, ["Carciofi alla giudia", "Tagliatelle ai funghi", "Abbacchio alla romana"]) == {
        "Carciofi alla giudia": 1, "Tagliatelle ai funghi": 0}


def test_un_leido_casa_con_un_solo_esperado():
    assert casar(["Risotto ai carciofi"], ["Risotto ai carciofi", "Risotto ai funghi"], minimo=0.5) == {"Risotto ai carciofi": 0}


def test_la_lectura_buena_de_qwen3_vl_saca_todo_bien_con_los_dos_perfiles():
    for perfil in ("lucia", "tom"):
        lectura = leer_y_pintar(LEIDO, PERFILES_DEMO[perfil], ANCHO, ALTO)
        assert medir(lectura, esperados()[perfil], precios()) == {
            "leidos": 7, "colores_bien": 7, "verdes_falsos": 0, "precios_bien": 7, "de_mas": 0, "total": 7}


def test_un_verde_donde_la_carta_dice_rojo_es_un_verde_falso():
    # Sin los números de alérgenos, la amatriciana pasa de rojo a gris con Lucía,
    # que no es verde falso. Si el lector se inventa que es vegetariana y sin el 1, sí.
    respuesta = respuesta_con(**{"Bucatini all'amatriciana": {"alergenos": "3, 7", "vegetariano": "sí"}})
    medida = medir(leer_y_pintar(respuesta, PERFILES_DEMO["lucia"], ANCHO, ALTO), esperados()["lucia"], precios())
    assert (medida["colores_bien"], medida["verdes_falsos"]) == (6, 1)


def test_un_precio_mal_y_un_plato_de_mas():
    datos = json.loads(respuesta_con(**{"Carciofi alla giudia": {"precio": 12.0}}))
    datos["platos"].append({"nombre": "Allergeni", "precio": 1.0})
    medida = medir(leer_y_pintar(json.dumps(datos), PERFILES_DEMO["tom"], ANCHO, ALTO), esperados()["tom"], precios())
    assert (medida["leidos"], medida["precios_bien"], medida["de_mas"]) == (7, 6, 1)


def test_si_la_foto_no_vale_el_viajero_no_ve_ningun_plato():
    lectura = leer_y_pintar("no es JSON", PERFILES_DEMO["lucia"], ANCHO, ALTO)
    assert medir(lectura, esperados()["lucia"], precios())["leidos"] == 0
    assert contar(lectura) == {"leidos": 0, "con_precio": 0}


def test_una_respuesta_cortada_cuenta_los_platos_enteros():
    lectura = leer_y_pintar(LEIDO[:LEIDO.index("Risotto") - 20], PERFILES_DEMO["tom"], ANCHO, ALTO)
    assert lectura.cortada
    assert contar(lectura) == {"leidos": 4, "con_precio": 4}


def test_las_marcas_llevan_precio_y_los_grises_una_interrogacion():
    lectura = leer_y_pintar(LEIDO, PERFILES_DEMO["lucia"], ANCHO, ALTO)
    rotulos = [m.etiqueta for m in marcas_de(lectura.platos, lectura.moneda)]
    assert rotulos[0] == "9 €" and rotulos[2] == "?"


def test_la_tabla_tiene_las_columnas_de_la_cabecera_y_guion_en_lo_que_falta():
    columnas = CABECERA.splitlines()[0].count("|")
    lleno = {"lector": "Qwen3-VL-4B", "carga_s": 40.1, "memoria_gb": 9.2, "cortada": [], "lectura_preparada_s": 60.0,
             "lectura_rione_s": 300.0, "rione_tom": {"leidos": 30, "con_precio": 29},
             **{f"preparada_{p}": {"leidos": 7, "colores_bien": 7, "verdes_falsos": 0, "precios_bien": 7, "total": 7}
                for p in ("lucia", "tom")}}
    assert linea_de_tabla(lleno).count("|") == columnas
    assert "| 7/7 · 7/7 |" in linea_de_tabla(lleno) and "| 30 (29) |" in linea_de_tabla(lleno)
    fallido = {"lector": "Qwen3-VL-2B", "memoria_gb": 0.0, "error": "OutOfMemoryError: ..."}
    assert linea_de_tabla(fallido).count("|") == columnas and linea_de_tabla(fallido).endswith("| OutOfMemoryError: ... |")


def test_el_nombre_de_archivo_de_cada_lector():
    assert nombre_de_archivo("EasyOCR + Qwen2.5-7B (4 bits)") == "EasyOCR_Qwen2.5-7B_4_bits"


def test_el_cuaderno_lleva_el_codigo_de_unlost_tal_cual_y_no_importa_unlost():
    codigo = "\n".join("".join(c["source"]) for c in construir()["cells"] if c["cell_type"] == "code")
    assert "from unlost." not in codigo
    assert "def platos_de_la_respuesta(" in codigo and "def pintar(" in codigo and "def leer_con(" in codigo
    assert "max_time=SEGUNDOS_MAXIMOS" in codigo
