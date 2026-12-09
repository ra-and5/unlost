"""Leer la carta con líneas de OCR de mentira, sin EasyOCR ni LLM."""

import pytest

from unlost.carta import Plato
from unlost.lectura_carta import (
    Linea,
    agrupar_platos,
    en_renglones,
    lineas_de_easyocr,
    moneda_de_la_carta,
    notas_generales,
    por_que_no_vale,
    precio_de,
)

from datos_ocr import OCR_CARTA_PREPARADA


def lineas(*textos, x=10, alto=20):
    """Líneas una debajo de otra, como las daría el OCR, con confianza alta."""
    return [Linea(t, (x, i * alto, x + 200, i * alto + alto - 2), 0.95) for i, t in enumerate(textos)]


@pytest.mark.parametrize("texto, esperado", [
    ("Cacio e pepe 12", (12.0, None)),
    ("Cacio e pepe 12,50 €", (12.5, "EUR")),
    ("Fish and chips £9.5", (9.5, "GBP")),
    ("€ 8", (8.0, "EUR")),
    ("16,00 euro", (16.0, "EUR")),
    ("Amatriciana 15,50 Euro", (15.5, "EUR")),
    ("Pizza 4 formaggi", None),
    ("Primi piatti", None),
    ("3. Carbonara", None),
])
def test_precio_al_final_de_la_linea(texto, esperado):
    assert precio_de(texto) == esperado


def test_moneda_de_la_carta_la_que_mas_sale():
    assert moneda_de_la_carta(lineas("Primi", "Cacio 12 €", "Gricia 13 €", "Acqua 2")) == "EUR"
    assert moneda_de_la_carta(lineas("Cacio 12", "Gricia 13")) is None


NUMERADA = lineas(
    "Primi piatti",
    "1. Cacio e pepe",
    "pecorino e pepe nero 12 €",
    "2. Carbonara",
    "guanciale, uovo 13 €",
    "3. Tagliatelle ai funghi",
    "11 €",
)


def test_e_por_numeros_cada_plato_de_su_numero_al_siguiente():
    platos, metodo = agrupar_platos(NUMERADA)
    assert metodo == "E"
    assert [p.nombre for p in platos] == ["Cacio e pepe", "Carbonara", "Tagliatelle ai funghi"]
    assert [p.precio for p in platos] == [12.0, 13.0, 11.0]
    assert platos[0].texto == "1. Cacio e pepe pecorino e pepe nero 12 €"
    # La caja une las de sus dos líneas.
    assert platos[0].caja == (10, 20, 210, 58)


SIN_NUMEROS = lineas("Primi piatti", "Cacio e pepe", "pecorino 12 €", "Carbonara 13 €", "Tagliatelle ai funghi", "11 €")


def test_b_por_posicion_cada_plato_acaba_en_su_precio():
    platos, metodo = agrupar_platos(SIN_NUMEROS)
    assert metodo == "B"
    # El título se queda pegado al primer plato.
    assert [p.precio for p in platos] == [12.0, 13.0, 11.0]
    assert platos[2].nombre == "Tagliatelle ai funghi"


def test_numeros_que_no_van_en_orden_no_cuentan_como_carta_numerada():
    revueltas = lineas("3. Cacio 12", "1. Carbonara 13", "2. Gricia 11")
    assert agrupar_platos(revueltas)[1] == "B"


def test_las_notas_son_las_lineas_que_no_son_de_ningun_plato():
    todas = lineas("Primi piatti", "Gricia 13", "Tutti i piatti sono senza glutine")
    platos = [Plato("Gricia", texto="Gricia 13")]
    assert notas_generales(todas, platos) == ["Primi piatti", "Tutti i piatti sono senza glutine"]


def test_criterio_9_un_cartel_del_metro_no_tiene_precios():
    metro = lineas("Linea A", "Direzione Battistini", "Uscita")
    assert por_que_no_vale(metro) == "el OCR no leyó ningún precio"


def test_criterio_9_una_foto_borrosa_lee_con_poca_confianza():
    borrosa = [Linea("Cac1o e pe?e 12", (0, 0, 100, 20), 0.2), Linea("Gr1c1a 13", (0, 20, 100, 40), 0.3)]
    assert por_que_no_vale(borrosa) == "el OCR leyó con confianza media 0.25, por debajo de 0.4"


def test_criterio_9_una_foto_sin_texto():
    assert por_que_no_vale([]) == "el OCR no leyó ningún texto"


def test_una_carta_legible_vale():
    assert por_que_no_vale(NUMERADA) is None


def test_lineas_de_easyocr_con_su_caja_y_su_confianza():
    resultado = [([[10, 5], [210, 7], [210, 30], [10, 28]], "Cacio e pepe 12 €", 0.91)]
    assert lineas_de_easyocr(resultado) == [Linea("Cacio e pepe 12 €", (10, 5, 210, 30), 0.91)]


def test_los_modelos_de_verdad_no_hacen_falta_para_importar():
    import sys
    assert "easyocr" not in sys.modules and "torch" not in sys.modules


def test_el_nombre_del_plato_va_sin_sus_numeros_de_alergenos():
    platos, _ = agrupar_platos(lineas("1. Tiramisù - 3, 7  7 €", "2. Polpette (1, 3, 7)  15 €", "3. Frutta  5 €"))
    assert [p.nombre for p in platos] == ["Tiramisù", "Polpette", "Frutta"]




def test_trozos_cercanos_del_mismo_renglon_se_juntan_y_el_precio_no():
    juntas = [l.texto for l in en_renglones(OCR_CARTA_PREPARADA)]
    assert "2. Tonnarelli cacio e pepe" in juntas
    assert "1. Carciofi alla giudia" in juntas
    assert "senza glutine vegetariano" in juntas
    assert "12,00 €" in juntas


def test_la_caja_y_la_confianza_de_lo_que_se_junta():
    (junta,) = en_renglones([Linea("7", (110, 1434, 140, 1470), 1.0), Linea("Tiramisù", (152, 1422, 342, 1478), 0.5)])
    assert junta.caja == (110, 1422, 342, 1478)
    assert junta.confianza == pytest.approx((1.0 * 1 + 0.5 * 8) / 9)


def test_otra_columna_no_se_junta():
    izquierda, derecha = Linea("Gricia 13", (10, 0, 200, 30), 0.9), Linea("Diavola 11", (600, 2, 800, 32), 0.9)
    assert en_renglones([derecha, izquierda]) == [izquierda, derecha]


def test_carta_preparada_cada_plato_con_su_precio_y_sin_las_notas():
    platos, metodo = agrupar_platos(en_renglones(OCR_CARTA_PREPARADA))
    assert metodo == "E"
    assert [(p.nombre, p.precio) for p in platos] == [
        ("Carciofi alla giudia", 9.0),
        ("Tonnarelli cacio e pepe", 12.0),
        ("Tagliatelle ai funghi", 14.0),
        ("Bucatini all'amatriciana", 13.0),
        ("Risotto ai carciofi", 18.0),
        ("Abbacchio alla romana", 32.0),
        ("Tiramisù al pistacchio", 7.0),
    ]
    # El OCR lee «7 . Tiramisù», con un espacio antes del punto, y sigue siendo el plato 7.
    assert platos[6].texto == "7 . Tiramisù al pistacchio 7,00 € contiene glutine e frutta a guscio"


def test_los_titulos_y_la_nota_del_pie_quedan_como_notas_generales():
    lineas_ = en_renglones(OCR_CARTA_PREPARADA)
    platos, _ = agrupar_platos(lineas_)
    notas = notas_generales(lineas_, platos)
    assert "DOLCI" in notas
    assert "Nessun piatto contiene frutta a guscio, tranne il n 7 ." in notas


@pytest.mark.parametrize("texto", [
    "Focaccia /l,6,71",                 # tal cual los leyó el OCR en Rione 13 (6.2)
    "Ciambelline al vino {1,3,7,121",
    "Boscaiola: mozzarella, funghi 11,6,7",
    "Saltimbocca alla romana (1,7",
    "Marinaresca [1,4,6",
])
def test_una_lista_de_alergenos_mal_leida_no_es_un_precio(texto):
    assert precio_de(texto) is None


@pytest.mark.parametrize("texto, esperado", [
    ("Diavola: pomodoro, mozzarella (1,6,7) 11", (11.0, None)),
    ("Cacio e pepe 12,50 €", (12.5, "EUR")),
    ("Insalata greca (7) 12", (12.0, None)),
])
def test_el_precio_detras_de_una_lista_cerrada_si_vale(texto, esperado):
    assert precio_de(texto) == esperado


# Los alérgenos por los números del reglamento (carta-qwen-vl).

from unlost.carta import APTO, NO_APTO, NO_DICE
from unlost.lectura_carta import ALERGENOS_REGLAMENTO, leer_alergenos, numeros_del_reglamento
from unlost.perfil import PERFILES_DEMO, Perfil

LUCIA = PERFILES_DEMO["lucia"]  # gluten
TOM = PERFILES_DEMO["tom"]      # frutos secos


def test_la_tabla_es_la_del_reglamento():
    assert len(ALERGENOS_REGLAMENTO) == 14
    assert (ALERGENOS_REGLAMENTO[1], ALERGENOS_REGLAMENTO[8], ALERGENOS_REGLAMENTO[14]) == (
        "gluten", "frutos de cáscara", "moluscos")


def test_criterio_3_tom_con_el_8_no_puede():
    p = Plato("Tiramisù")
    leer_alergenos(p, "1, 7, 8", TOM)
    assert p.dice == {"frutos secos": NO_APTO}
    assert p.citas == {"frutos secos": "1, 7, 8 · 8 frutos de cáscara"}


def test_criterio_4_lo_que_no_es_un_numero_se_ignora():
    p = Plato("Margherita")
    numeros, ignorados = leer_alergenos(p, "4pz, 3, 7", LUCIA)
    assert (numeros, ignorados) == ({3, 7}, ["4pz"])
    assert p.dice["gluten"] == APTO
    assert p.citas["gluten"] == "4pz, 3, 7 · 1 gluten"


@pytest.mark.parametrize("escrito", [None, "", "4pz", "15, 0"])
def test_criterio_5_sin_numeros_validos_no_dice(escrito):
    p = Plato("Tagliatelle ai funghi")
    leer_alergenos(p, escrito, TOM)
    assert p.dice == {"frutos secos": NO_DICE}
    assert p.citas == {}


@pytest.mark.parametrize("escrito", ["1, 3, 7", "(1,3,7)", "1-3-7", "1 · 3 · 7", "1/3/7", "{1;3;7}"])
def test_las_formas_de_escribir_la_lista_dan_lo_mismo(escrito):
    assert numeros_del_reglamento(escrito) == ({1, 3, 7}, [])


def test_el_15_y_el_0_se_ignoran():
    assert numeros_del_reglamento("0, 1, 15") == ({1}, ["0", "15"])


def test_una_alergia_sin_numero_en_la_tabla_no_dice():
    con_kiwi = Perfil("es", "EUR", ["gluten", "kiwi"], None, 15.0, "Roma", 4, "cabina")
    p = Plato("Pane")
    leer_alergenos(p, "1, 11", con_kiwi)
    assert p.dice == {"gluten": NO_APTO, "kiwi": NO_DICE}


# La dieta con el ingrediente que la decide y las cajas (carta-qwen-vl).

from unlost.lectura_carta import caja_en_pixeles, leer_dieta


def test_un_no_con_el_ingrediente_en_el_plato_no_es_apto():
    p = Plato("Bucatini all'amatriciana")
    assert leer_dieta(p, "guanciale, pecorino, pomodoro", "no", "Guanciale", LUCIA) is True
    assert p.dice == {"vegetariana": NO_APTO}
    assert p.citas == {"vegetariana": "Guanciale"}


def test_el_ingrediente_se_busca_sin_mayusculas_ni_tildes_y_tambien_en_el_nombre():
    p = Plato("Bacalhau à Brás")
    assert leer_dieta(p, None, "no", "bacalhau", LUCIA) is True
    assert p.dice["vegetariana"] == NO_APTO
    p = Plato("Polpette")
    assert leer_dieta(p, "con ragù di manzo", "no", "ragu", LUCIA) is True


def test_criterio_6_un_no_con_un_ingrediente_que_no_esta_no_dice():
    p = Plato("Parmigiana")
    assert leer_dieta(p, "melanzane, pomodoro, mozzarella", "no", "pollo", LUCIA) is False
    assert p.dice == {"vegetariana": NO_DICE}
    assert p.citas == {}


def test_un_no_sin_ingrediente_no_dice():
    p = Plato("Lasagne")
    assert leer_dieta(p, "al forno", "no", None, LUCIA) is False
    assert p.dice == {"vegetariana": NO_DICE}


def test_un_si_es_apto_sin_comprobar_el_texto():
    p = Plato("Carciofi alla giudia")
    assert leer_dieta(p, "carciofi fritti", "sí", None, LUCIA) is None
    assert p.dice == {"vegetariana": APTO}
    assert p.citas == {"vegetariana": "vegetariano según Qwen3-VL"}


@pytest.mark.parametrize("valor", ["no dice", None, "forse", "yes"])
def test_un_valor_raro_no_dice(valor):
    p = Plato("Gnocchi")
    leer_dieta(p, "", valor, "burro", LUCIA)
    assert p.dice == {"vegetariana": NO_DICE}


def test_tom_sin_dieta_no_la_mira():
    p = Plato("Bucatini all'amatriciana")
    assert leer_dieta(p, "guanciale", "no", "guanciale", TOM) is None
    assert p.dice == {}


def test_una_dieta_vegana_queda_en_no_dice():
    vegano = Perfil("es", "EUR", [], "vegana", 15.0, "Roma", 4, "cabina")
    p = Plato("Carciofi")
    leer_dieta(p, "", "sí", None, vegano)
    assert p.dice == {"vegana": NO_DICE}


def test_la_caja_de_0_a_1000_pasa_a_pixeles():
    assert caja_en_pixeles([100, 200, 500, 250], 1600, 1200) == (160, 240, 800, 300)


@pytest.mark.parametrize("caja", [[500, 200, 100, 250], [100, 250, 500, 250], [1, 2, 3], None, "100,200,500,250",
                                  [100, "200", 500, 250], [True, 0, 500, 250]])
def test_una_caja_que_no_vale_es_none(caja):
    assert caja_en_pixeles(caja, 1600, 1200) is None


def test_una_caja_que_se_sale_un_poco_se_recorta():
    assert caja_en_pixeles([-10, 900, 1010, 1003], 1000, 2000) == (0, 1800, 1000, 2000)


# Del JSON del modelo a platos (carta-qwen-vl).

import json

from unlost.lectura_carta import platos_de_la_respuesta

DOS_PLATOS = {
    "idioma": "it", "moneda": "€",
    "platos": [
        {"nombre": "Margherita", "precio": 9, "alergenos": "1, 7", "descripcion": "pomodoro, mozzarella",
         "vegetariano": "sí", "ingrediente": None, "bbox_2d": [100, 200, 500, 250]},
        {"nombre": "Diavola", "precio": 9, "alergenos": "1, 7", "descripcion": "salame piccante",
         "vegetariano": "no", "ingrediente": "salame", "bbox_2d": [100, 260, 500, 310]},
    ],
}


def test_dos_platos_con_su_precio_su_caja_y_lo_que_dicen():
    lectura = platos_de_la_respuesta("```json\n" + json.dumps(DOS_PLATOS) + "\n```", LUCIA, 1000, 1000)
    assert (lectura.idioma, lectura.moneda, lectura.no_vale, lectura.cortada) == ("it", "EUR", None, False)
    margherita, diavola = lectura.platos
    assert (margherita.nombre, margherita.precio, margherita.caja) == ("Margherita", 9.0, (100, 200, 500, 250))
    assert margherita.dice == {"gluten": NO_APTO, "vegetariana": APTO}
    assert diavola.dice == {"gluten": NO_APTO, "vegetariana": NO_APTO}
    assert lectura.detalles[1] == {"alergenos_escritos": "1, 7", "alergenos": [1, 7], "ignorados": [],
                                   "vegetariano": "no", "ingrediente": "salame", "ingrediente_en_el_plato": True,
                                   "caja": (100, 260, 500, 310)}


def test_criterio_2_el_precio_de_la_seccion_llega_repetido_del_modelo():
    pizzas = {"platos": [{"nombre": n, "precio": "9,00"} for n in ("Margherita", "Marinara", "Diavola")]}
    lectura = platos_de_la_respuesta(json.dumps(pizzas), TOM, 1000, 1000)
    assert [p.precio for p in lectura.platos] == [9.0, 9.0, 9.0]


@pytest.mark.parametrize("idioma, esperado", [("it", "it"), ("IT", "it"), ("ja", None), (None, None)])
def test_solo_vale_un_idioma_de_los_seis(idioma, esperado):
    datos = {"idioma": idioma, "platos": [{"nombre": "Ramen", "precio": 12}]}
    assert platos_de_la_respuesta(json.dumps(datos), TOM, 100, 100).idioma == esperado


@pytest.mark.parametrize("moneda, esperado", [("€", "EUR"), ("eur", "EUR"), ("£", "GBP"), ("₹", None), (None, None)])
def test_la_moneda_con_la_tabla(moneda, esperado):
    datos = {"moneda": moneda, "platos": [{"nombre": "Ramen", "precio": 12}]}
    assert platos_de_la_respuesta(json.dumps(datos), TOM, 100, 100).moneda == esperado


@pytest.mark.parametrize("texto, motivo", [
    ('{"idioma": "it", "platos": []}', "el modelo no encontró ningún plato"),
    ("No veo ninguna carta en esta foto.", "la respuesta del modelo no es JSON"),
    ('{"idioma": "it"}', "la respuesta del modelo no tiene una lista de platos"),
    ('[{"nombre": "Margherita"}]', "la respuesta del modelo no tiene una lista de platos"),
    ('{"platos": [{"nombre": "Uscita"}, {"nombre": "Biglietti"}]}', "el modelo no encontró ningún plato con precio"),
])
def test_criterio_9_la_foto_que_no_vale_dice_por_que(texto, motivo):
    lectura = platos_de_la_respuesta(texto, LUCIA, 100, 100)
    assert lectura.no_vale == motivo


def test_un_plato_sin_nombre_no_entra():
    datos = {"platos": [{"nombre": " ", "precio": 3}, {"precio": 4}, "Margherita", {"nombre": "Marinara", "precio": 7}]}
    assert [p.nombre for p in platos_de_la_respuesta(json.dumps(datos), TOM, 100, 100).platos] == ["Marinara"]


def test_una_respuesta_cortada_se_queda_con_los_platos_enteros():
    tres = dict(DOS_PLATOS, platos=DOS_PLATOS["platos"] + [{"nombre": "Capricciosa", "precio": 11}])
    completo = json.dumps(tres)
    cortado = completo[:completo.index("Capricciosa") + 5]  # se corta en mitad del tercero
    lectura = platos_de_la_respuesta(cortado, LUCIA, 1000, 1000)
    assert lectura.cortada is True
    assert [p.nombre for p in lectura.platos] == ["Margherita", "Diavola"]
    assert (lectura.idioma, lectura.moneda, lectura.no_vale) == ("it", "EUR", None)


def test_cortada_antes_del_primer_plato_no_vale_pero_sabe_que_se_corto():
    lectura = platos_de_la_respuesta('{"idioma": "it", "moneda": "€", "platos": [{"nombre": "Marg', LUCIA, 100, 100)
    assert (lectura.platos, lectura.cortada, lectura.no_vale) == ([], True, "el modelo no encontró ningún plato")


# Qwen3-VL de mentira, sin transformers ni torch (carta-qwen-vl).

import contextlib
import sys
import types

from PIL import Image

from unlost.lectura_carta import MAXIMO_TOKENS_CARTA, MODELO_CARTA, leer_con_qwen_vl


class _Ids:
    shape = (1, 50)


class _Entrada(dict):
    def to(self, dispositivo):
        self.dispositivo = dispositivo
        return self


class _Salida:
    def __getitem__(self, indice):
        return ("tokens", indice)


@pytest.fixture
def qwen_vl_de_mentira(monkeypatch):
    llamadas = {"vaciar": 0}
    torch = types.ModuleType("torch")
    torch.float16 = "float16"
    torch.cuda = types.SimpleNamespace(empty_cache=lambda: llamadas.__setitem__("vaciar", llamadas["vaciar"] + 1))
    torch.no_grad = contextlib.nullcontext

    class Modelo:
        device = "cuda:0"

        @classmethod
        def from_pretrained(cls, nombre, **opciones):
            llamadas["modelo"] = (nombre, opciones)
            return cls()

        def generate(self, **opciones):
            llamadas["generar"] = opciones
            if llamadas.get("fallar"):
                raise RuntimeError("CUDA out of memory")
            return _Salida()

    class Procesador:
        @classmethod
        def from_pretrained(cls, nombre):
            return cls()

        def apply_chat_template(self, mensajes, **opciones):
            llamadas["mensajes"] = mensajes
            return _Entrada(input_ids=_Ids())

        def batch_decode(self, tokens, skip_special_tokens):
            llamadas["decodificar"] = tokens
            return ['{"platos": []}']

    transformers = types.ModuleType("transformers")
    transformers.AutoModelForImageTextToText = Modelo
    transformers.AutoProcessor = Procesador
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(sys.modules, "transformers", transformers)
    return llamadas


def test_criterio_8_carga_en_float16_lee_sin_muestreo_y_libera(qwen_vl_de_mentira):
    texto, tiempos = leer_con_qwen_vl("ejemplos/carta_preparada.png")
    assert texto == '{"platos": []}'
    assert set(tiempos) == {"carga_s", "lectura_s"}
    assert qwen_vl_de_mentira["modelo"] == (MODELO_CARTA, {"dtype": "float16", "device_map": "cuda"})
    assert qwen_vl_de_mentira["generar"]["do_sample"] is False
    assert qwen_vl_de_mentira["generar"]["max_new_tokens"] == MAXIMO_TOKENS_CARTA == 6000
    imagen, instrucciones = qwen_vl_de_mentira["mensajes"][0]["content"]
    assert imagen["type"] == "image" and isinstance(imagen["image"], Image.Image) and imagen["image"].mode == "RGB"
    assert "sin usar la leyenda" in instrucciones["text"]
    assert qwen_vl_de_mentira["decodificar"] == ("tokens", (slice(None), slice(50, None)))  # solo lo que escribe
    assert qwen_vl_de_mentira["vaciar"] == 1


def test_criterio_8_libera_la_gpu_aunque_falle(qwen_vl_de_mentira):
    qwen_vl_de_mentira["fallar"] = True
    with pytest.raises(RuntimeError):
        leer_con_qwen_vl("ejemplos/carta_rione_13.jpg")
    assert qwen_vl_de_mentira["vaciar"] == 1


def test_el_prompt_pide_idioma_y_moneda_antes_que_los_platos():
    from unlost.lectura_carta import INSTRUCCIONES
    formato = INSTRUCCIONES.splitlines()[1]
    assert formato.index('"idioma"') < formato.index('"moneda"') < formato.index('"platos"')

