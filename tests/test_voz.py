from unlost.voz import hablar, transcribir


class WhisperDeMentira:
    def __init__(self):
        self.idioma_recibido = None

    def transcribe(self, audio, language=None):
        self.idioma_recibido = language
        return {"text": "  ¿qué puedo comer aquí?  "}


def test_transcribe_en_el_idioma_del_perfil():
    # Criterio 7
    whisper = WhisperDeMentira()
    texto = transcribir("pregunta.wav", "es", modelo=whisper)
    assert whisper.idioma_recibido == "es"
    assert texto == "¿qué puedo comer aquí?"


class GttsDeMentira:
    llamadas = []

    def __init__(self, text, lang):
        self.text, self.lang = text, lang

    def save(self, ruta):
        GttsDeMentira.llamadas.append((self.text, self.lang, ruta))


def test_habla_en_el_idioma_del_perfil(tmp_path):
    # Criterio 9
    GttsDeMentira.llamadas.clear()
    ruta = str(tmp_path / "respuesta.mp3")
    devuelta = hablar("Vale, miro la carta.", "es", ruta=ruta, tts=GttsDeMentira)
    assert GttsDeMentira.llamadas == [("Vale, miro la carta.", "es", ruta)]
    assert devuelta == ruta
