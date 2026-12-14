"""Leer la carta con respuestas de Qwen3-VL de mentira, sin transformers ni torch."""

import contextlib
import json
import sys
import types

import pytest
from PIL import Image

from unlost.carta import APTO, NO_APTO, NO_DICE, Plato
from unlost.lectura_carta import (
    ALERGENOS_REGLAMENTO,
    INSTRUCCIONES,
    MAXIMO_TOKENS_CARTA,
    MODELO_CARTA,
    caja_en_pixeles,
    leer_alergenos,
    leer_con_qwen_vl,
    leer_dieta,
    numeros_del_reglamento,
    platos_de_la_respuesta,
)
from unlost.perfil import PERFILES_DEMO, Perfil


# Los alérgenos por los números del reglamento.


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


# La dieta con el ingrediente que la decide y las cajas.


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
                                  [100, "200", 500, 250]])
def test_una_caja_que_no_vale_es_none(caja):
    assert caja_en_pixeles(caja, 1600, 1200) is None


def test_una_caja_que_se_sale_un_poco_se_recorta():
    assert caja_en_pixeles([-10, 900, 1010, 1003], 1000, 2000) == (0, 1800, 1000, 2000)


# Del JSON del modelo a platos.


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
    assert lectura.detalles[1] == {"descripcion": "salame piccante", "alergenos_escritos": "1, 7", "alergenos": [1, 7], "ignorados": [],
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


@pytest.mark.parametrize("moneda, esperado", [("€", "EUR"), ("eur", "EUR"), ("£", "GBP"), ("₹", None), (None, None),
                                              ("元", "CNY"), ("rmb", "CNY"), ("人民币", "CNY"), ("CNY", "CNY")])
def test_la_moneda_con_la_tabla(moneda, esperado):
    datos = {"moneda": moneda, "platos": [{"nombre": "Ramen", "precio": 12}]}
    assert platos_de_la_respuesta(json.dumps(datos), TOM, 100, 100).moneda == esperado


@pytest.mark.parametrize("idioma, esperado", [("zh", "CNY"), ("zh-cn", "CNY"), ("ja", "JPY"), ("it", "JPY"), (None, "JPY")])
def test_el_yen_de_una_carta_china_es_yuan(idioma, esperado):
    datos = {"idioma": idioma, "moneda": "¥", "platos": [{"nombre": "麻婆豆腐", "precio": 42}]}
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


# Qwen3-VL de mentira, sin transformers ni torch.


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
    texto, tiempos = leer_con_qwen_vl("ejemplos/2-carta/carta_preparada.png")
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
        leer_con_qwen_vl("ejemplos/2-carta/carta_rione_13.jpg")
    assert qwen_vl_de_mentira["vaciar"] == 1


def test_el_prompt_pide_idioma_y_moneda_antes_que_los_platos():
    formato = INSTRUCCIONES.splitlines()[1]
    assert formato.index('"idioma"') < formato.index('"moneda"') < formato.index('"platos"')
