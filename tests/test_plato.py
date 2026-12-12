"""La imagen del plato sin GPU: la frase, el número que dice el viajero, la
pregunta pendiente, el rótulo y SD 3.5 Medium de mentira."""

import sys
import types

import pytest
from PIL import Image

from unlost.plato import (
    FRASES_PLATO,
    GUIA,
    LADO,
    MODELO_PLATO,
    PASOS,
    borrar_pendiente,
    dibujar_con_sd35,
    frase_del_plato,
    guardar_pendiente,
    leer_pendiente,
    numero_dicho,
    plato_con_numero,
    rotular,
    sin_alergenos,
)

VERDES = [
    {"numero": 1, "nombre": "Carciofi alla giudia", "descripcion": "carciofi fritti · vegetariano"},
    {"numero": 2, "nombre": "Tonnarelli cacio e pepe", "descripcion": "pasta senza glutine, pecorino, pepe · vegetariano"},
]


def test_la_frase_es_la_de_la_comparacion():
    frase = frase_del_plato("Carciofi alla giudia", "carciofi fritti · vegetariano")
    assert frase == ("Carciofi alla giudia, carciofi fritti, vegetariano. "
                     "Food photography of the dish served on a plate in a restaurant.")


def test_los_numeros_de_alergenos_no_van_al_modelo():
    # Lo que copió Qwen3-VL de la carta preparada en Colab el 12/12.
    frase = frase_del_plato("Bucatini all'amatriciana", "guanciale, pecorino, pomodoro (1, 3, 7)")
    assert frase == ("Bucatini all'amatriciana, guanciale, pecorino, pomodoro. "
                     "Food photography of the dish served on a plate in a restaurant.")


def test_los_parentesis_con_palabras_se_quedan():
    assert sin_alergenos("vegetariano (7) · patate (al forno)") == "vegetariano · patate (al forno)"
    assert sin_alergenos("pomodoro ()") == "pomodoro ()"


def test_sin_descripcion_solo_el_nombre():
    frase = frase_del_plato("Tiramisù", "")
    assert frase == "Tiramisù. Food photography of the dish served on a plate in a restaurant."


@pytest.mark.parametrize("oido, numero", [
    ("El 2.", 2),
    ("El 2º", 2),
    ("2nd", 2),
    ("El segundo.", 2),
    ("El dos", 2),
    ("The second one.", 2),
    ("Number three, please.", 3),
    ("Quiero ver una foto del tres.", 3),
    ("El tercero", 3),
    ("El séptimo", 7),
    ("El 9.", 9),
])
def test_criterio_2_el_numero_sale_de_lo_que_oye_whisper(oido, numero):
    assert numero_dicho(oido) == numero


@pytest.mark.parametrize("oido", ["¿Dónde estoy?", "Quiero ver una foto", "What can I eat here?", ""])
def test_sin_numero_no_hay_plato(oido):
    assert numero_dicho(oido) is None


def test_la_cifra_va_antes_que_la_palabra():
    # «one» es una palabra de número, pero la cifra manda.
    assert numero_dicho("I want to see number 4, that one") == 4


def test_la_pregunta_pendiente_se_guarda_se_lee_y_se_borra(tmp_path):
    carpeta = str(tmp_path)
    assert leer_pendiente(carpeta) is None
    guardar_pendiente(VERDES, carpeta)
    assert leer_pendiente(carpeta) == VERDES
    borrar_pendiente(carpeta)
    assert leer_pendiente(carpeta) is None
    borrar_pendiente(carpeta)  # borrar dos veces no falla


def test_el_plato_con_su_numero():
    assert plato_con_numero(VERDES, 2)["nombre"] == "Tonnarelli cacio e pepe"
    assert plato_con_numero(VERDES, 9) is None


def test_criterio_2_la_imagen_dice_que_es_orientativa():
    imagen = Image.new("RGB", (LADO, LADO), "white")
    rotulada = rotular(imagen, FRASES_PLATO["es"]["rotulo"])
    assert rotulada.size == (LADO, LADO)
    assert rotulada.getpixel((2, LADO - 2)) == (0, 0, 0)  # la franja de abajo
    assert rotulada.getpixel((2, 2)) == (255, 255, 255)   # el resto, tal cual


def test_el_rotulo_en_los_dos_idiomas():
    assert FRASES_PLATO["es"]["rotulo"] == "Imagen orientativa"
    assert FRASES_PLATO["en"]["rotulo"] == "Illustrative image"


def test_plato_no_necesita_torch_para_importar():
    assert "diffusers" not in sys.modules


@pytest.fixture
def sd35_de_mentira(monkeypatch):
    """torch y diffusers de mentira que apuntan cómo se carga y se llama el modelo."""
    llamadas = {"vaciar": 0, "fallar": False}

    torch = types.ModuleType("torch")
    torch.float16 = "float16"
    torch.cuda = types.SimpleNamespace(empty_cache=lambda: llamadas.update(vaciar=llamadas["vaciar"] + 1))

    class Generador:
        def __init__(self, dispositivo):
            llamadas["generador"] = dispositivo

        def manual_seed(self, semilla):
            llamadas["semilla"] = semilla
            return self

    torch.Generator = Generador

    class Tubo:
        @classmethod
        def from_pretrained(cls, modelo, **opciones):
            llamadas["modelo"] = (modelo, opciones)
            return cls()

        def to(self, dispositivo):
            llamadas["dispositivo"] = dispositivo
            return self

        def __call__(self, frase, **opciones):
            if llamadas["fallar"]:
                raise RuntimeError("sin memoria")
            llamadas["dibujar"] = (frase, opciones)
            return types.SimpleNamespace(images=[Image.new("RGB", (LADO, LADO), "white")])

    diffusers = types.ModuleType("diffusers")
    diffusers.StableDiffusion3Pipeline = Tubo
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(sys.modules, "diffusers", diffusers)
    return llamadas


def test_criterio_9_carga_sin_t5_en_float16_dibuja_y_libera(sd35_de_mentira):
    imagen, tiempos = dibujar_con_sd35("Tonnarelli cacio e pepe. Food photography")
    assert imagen.size == (LADO, LADO)
    assert set(tiempos) == {"carga_s", "dibujo_s"}
    modelo, opciones = sd35_de_mentira["modelo"]
    assert modelo == MODELO_PLATO == "stabilityai/stable-diffusion-3.5-medium"
    assert opciones == {"text_encoder_3": None, "tokenizer_3": None, "torch_dtype": "float16"}
    assert sd35_de_mentira["dispositivo"] == "cuda"
    frase, ajustes = sd35_de_mentira["dibujar"]
    assert frase == "Tonnarelli cacio e pepe. Food photography"
    assert ajustes["num_inference_steps"] == PASOS == 40
    assert ajustes["guidance_scale"] == GUIA == 4.5
    assert sd35_de_mentira["semilla"] == 0
    assert sd35_de_mentira["vaciar"] == 1


def test_criterio_9_libera_la_gpu_aunque_falle(sd35_de_mentira):
    sd35_de_mentira["fallar"] = True
    with pytest.raises(RuntimeError):
        dibujar_con_sd35("Tiramisù")
    assert sd35_de_mentira["vaciar"] == 1
