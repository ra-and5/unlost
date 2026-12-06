"""El asistente. Oye al viajero, decide qué pide, le contesta en voz alta y deja
registro de todo."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from unlost.clasificador import MODELO_LLM, decidir, mensaje, puntuar_opciones
from unlost.perfil import Perfil
from unlost.registro import RUTA_REGISTRO, registrar
from unlost.voz import MODELO_VOZ, MODELO_WHISPER, hablar, transcribir

CARPETA_SALIDAS = "salidas"


@dataclass
class Respuesta:
    oido: str            # lo que entendió Whisper
    eleccion: str        # carta, cinta, preparar, album, ninguna o duda
    texto: str           # lo que contesta Unlost
    audio: str | None    # ruta del mp3 con la respuesta hablada


def ruta_salida(audio: str, extension: str, carpeta: str = CARPETA_SALIDAS) -> str:
    """Dónde se guarda una salida de la petición. Lleva el nombre del audio de
    entrada, para saber de qué ejemplo es y que una petición no pise a otra."""
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    return str(Path(carpeta) / f"{Path(audio).stem}.{extension}")


def atender(
    audio: str,
    perfil: Perfil,
    imagen: str | None = None,
    transcribir=transcribir,
    puntuar=puntuar_opciones,
    hablar=hablar,
    ruta_registro: str = RUTA_REGISTRO,
    carpeta_salidas: str = CARPETA_SALIDAS,
) -> Respuesta:
    # imagen es la ruta de lo que ven las gafas, una foto o un vídeo. La base
    # solo la apunta en el registro, y cada funcionalidad decide cómo leerla.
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
        ruta_audio = hablar(texto, perfil.idioma, ruta_salida(audio, "mp3", carpeta_salidas))
    except Exception as error:
        ruta_audio = None
        error_voz = f"{type(error).__name__}: {error}"

    registrar(
        {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "audio": audio,
            "imagen": imagen,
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
            "audio_respuesta": ruta_audio,
            "error_voz": error_voz,
        },
        ruta_registro,
    )
    return Respuesta(oido, decision.eleccion, texto, ruta_audio)
