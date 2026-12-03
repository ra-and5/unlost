"""Oír y hablar. Whisper transcribe y gTTS contesta, los dos en el idioma del
perfil, porque sin idioma Whisper puede transcribir en otro (pasó en hebreo)."""

MODELO_WHISPER = "small"
MODELO_VOZ = "gTTS"
RUTA_RESPUESTA = "respuesta.mp3"

_whisper = None  # se carga la primera vez que hace falta


def _cargar_whisper():
    global _whisper
    if _whisper is None:
        # Import aquí dentro para poder probar Unlost sin whisper instalado.
        import whisper

        _whisper = whisper.load_model(MODELO_WHISPER)
    return _whisper


def transcribir(audio: str, idioma: str, modelo=None) -> str:
    modelo = modelo or _cargar_whisper()
    resultado = modelo.transcribe(audio, language=idioma)
    return resultado["text"].strip()


def hablar(texto: str, idioma: str, ruta: str = RUTA_RESPUESTA, tts=None) -> str:
    """Guarda la respuesta hablada en un mp3 y devuelve su ruta.
    gTTS es un servicio de Google y necesita internet."""
    if tts is None:
        from gtts import gTTS as tts

    tts(text=texto, lang=idioma).save(ruta)
    return ruta
