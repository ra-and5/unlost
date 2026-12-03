"""El asistente. Oye al viajero, decide qué pide, le contesta en voz alta y deja
registro de todo."""

from dataclasses import dataclass
from datetime import datetime

from unlost.clasificador import MODELO_LLM, decidir, mensaje, puntuar_opciones
from unlost.perfil import Perfil
from unlost.registro import RUTA_REGISTRO, registrar
from unlost.voz import MODELO_VOZ, MODELO_WHISPER, hablar, transcribir


@dataclass
class Respuesta:
    oido: str            # lo que entendió Whisper
    eleccion: str        # carta, timo, maleta, ninguna o duda
    texto: str           # lo que contesta Unlost
    audio: str | None    # ruta del mp3 con la respuesta hablada


def atender(
    audio: str,
    perfil: Perfil,
    transcribir=transcribir,
    puntuar=puntuar_opciones,
    hablar=hablar,
    ruta_registro: str = RUTA_REGISTRO,
) -> Respuesta:
    # Los modelos llegan como argumentos para que los tests puedan pasar unos
    # de mentira. Por defecto son los de verdad.
    oido = transcribir(audio, perfil.idioma)
    seguridades = puntuar(oido)
    decision = decidir(seguridades)
    texto = mensaje(decision, perfil.idioma)
    # gTTS necesita internet. Si falla, Unlost devuelve el texto igualmente y
    # apunta por qué no hubo voz, en vez de perder la respuesta entera.
    error_voz = None
    try:
        ruta_audio = hablar(texto, perfil.idioma)
    except Exception as error:
        ruta_audio = None
        error_voz = f"{type(error).__name__}: {error}"

    registrar(
        {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "audio": audio,
            "oido": oido,
            "idioma": perfil.idioma,
            "eleccion": decision.eleccion,
            "seguridades": {o: round(s, 3) for o, s in seguridades.items()},
            "modelos": {
                "transcripcion": f"whisper-{MODELO_WHISPER}",
                "clasificacion": MODELO_LLM,
                "voz": MODELO_VOZ,
            },
            "motivo": decision.motivo,
            "respuesta": texto,
            "error_voz": error_voz,
        },
        ruta_registro,
    )
    return Respuesta(oido, decision.eleccion, texto, ruta_audio)
