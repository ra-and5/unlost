"""Un test por criterio de aceptación de la historia 1, con modelos de mentira."""

import json

import pytest

from unlost.asistente import atender
from unlost.perfil import PERFILES_DEMO

LUCIA = PERFILES_DEMO["lucia"]  # español
TOM = PERFILES_DEMO["tom"]      # inglés

SEGURIDADES = {
    "carta": {"carta": 0.90, "timo": 0.05, "maleta": 0.03, "ninguna": 0.02},
    "timo": {"carta": 0.05, "timo": 0.85, "maleta": 0.05, "ninguna": 0.05},
    "maleta": {"carta": 0.02, "timo": 0.03, "maleta": 0.92, "ninguna": 0.03},
    "ninguna": {"carta": 0.05, "timo": 0.05, "maleta": 0.05, "ninguna": 0.85},
    "duda": {"carta": 0.55, "timo": 0.40, "maleta": 0.03, "ninguna": 0.02},
}


class Modelos:
    """Whisper, LLM y gTTS de mentira que apuntan lo que reciben."""

    def __init__(self, frase, seguridades):
        self.frase, self.seguridades = frase, seguridades
        self.idioma_transcripcion = None
        self.dicho = None

    def transcribir(self, audio, idioma):
        self.idioma_transcripcion = idioma
        return self.frase

    def puntuar(self, frase):
        assert frase == self.frase
        return self.seguridades

    def hablar(self, texto, idioma):
        self.dicho = (texto, idioma)
        return "respuesta.mp3"


def pedir(frase, caso, perfil, tmp_path):
    modelos = Modelos(frase, SEGURIDADES[caso])
    respuesta = atender(
        "pregunta.wav",
        perfil,
        transcribir=modelos.transcribir,
        puntuar=modelos.puntuar,
        hablar=modelos.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"),
    )
    return respuesta, modelos


def test_criterio_1_carta(tmp_path):
    respuesta, _ = pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    assert respuesta.eleccion == "carta"


@pytest.mark.parametrize("frase", ["¿me están timando?", "¿estoy pagando de más?"])
def test_criterio_2_timo(frase, tmp_path):
    respuesta, _ = pedir(frase, "timo", LUCIA, tmp_path)
    assert respuesta.eleccion == "timo"


@pytest.mark.parametrize("frase", ["preparar la mochila", "preparar la maleta"])
def test_criterio_3_maleta(frase, tmp_path):
    respuesta, _ = pedir(frase, "maleta", LUCIA, tmp_path)
    assert respuesta.eleccion == "maleta"


def test_criterio_4_carta_en_ingles(tmp_path):
    respuesta, modelos = pedir("what can I eat here?", "carta", TOM, tmp_path)
    assert respuesta.eleccion == "carta"
    assert respuesta.texto == "OK, let me check the menu."
    assert modelos.idioma_transcripcion == "en"


def test_criterio_5_ninguna(tmp_path):
    respuesta, _ = pedir("¿qué tiempo hace mañana?", "ninguna", LUCIA, tmp_path)
    assert respuesta.eleccion == "ninguna"
    assert respuesta.texto.startswith("Eso no lo sé hacer.")
    for cosa in ("carta", "timando", "maleta"):
        assert cosa in respuesta.texto


def test_criterio_6_duda(tmp_path):
    respuesta, _ = pedir("¿Merece la pena comer aquí?", "duda", LUCIA, tmp_path)
    assert respuesta.eleccion == "duda"
    assert respuesta.texto == (
        "No estoy seguro de lo que me pides. "
        "¿Quieres saber qué puedes comer o si el precio es justo?"
    )


def test_criterio_7_transcribe_en_espanol(tmp_path):
    _, modelos = pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    assert modelos.idioma_transcripcion == "es"


def test_criterio_8_registro(tmp_path):
    pedir("¿qué tiempo hace mañana?", "ninguna", LUCIA, tmp_path)
    lineas = (tmp_path / "registro.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1

    entrada = json.loads(lineas[0])
    assert entrada["oido"] == "¿qué tiempo hace mañana?"
    assert entrada["idioma"] == "es"
    assert entrada["eleccion"] == "ninguna"
    assert entrada["seguridades"] == SEGURIDADES["ninguna"]
    assert "ninguna" in entrada["motivo"]
    assert set(entrada["modelos"]) == {"transcripcion", "clasificacion", "voz"}
    assert entrada["respuesta"].startswith("Eso no lo sé hacer.")
    assert "fecha" in entrada


def test_criterio_9_contesta_en_voz_alta_en_espanol(tmp_path):
    respuesta, modelos = pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    assert modelos.dicho == ("Vale, miro la carta.", "es")
    assert respuesta.audio == "respuesta.mp3"


def test_sin_internet_devuelve_el_texto_y_lo_registra(tmp_path):
    def hablar_sin_internet(texto, idioma):
        raise ConnectionError("no hay conexión con Google")

    modelos = Modelos("¿qué puedo comer aquí?", SEGURIDADES["carta"])
    respuesta = atender(
        "pregunta.wav",
        LUCIA,
        transcribir=modelos.transcribir,
        puntuar=modelos.puntuar,
        hablar=hablar_sin_internet,
        ruta_registro=str(tmp_path / "registro.jsonl"),
    )
    assert respuesta.texto == "Vale, miro la carta."
    assert respuesta.audio is None

    entrada = json.loads((tmp_path / "registro.jsonl").read_text(encoding="utf-8"))
    assert entrada["respuesta"] == "Vale, miro la carta."
    assert entrada["error_voz"] == "ConnectionError: no hay conexión con Google"


def test_con_voz_el_registro_no_tiene_error(tmp_path):
    pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    entrada = json.loads((tmp_path / "registro.jsonl").read_text(encoding="utf-8"))
    assert entrada["error_voz"] is None
