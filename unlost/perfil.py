"""El perfil del viajero, con solo los campos que lee alguna pieza de Unlost."""

from dataclasses import dataclass

# Idiomas para los que Unlost tiene mensajes. El código ISO vale tal cual
# para Whisper (language) y para gTTS (lang).
IDIOMAS = ("es", "en")
EQUIPAJES = ("cabina", "facturada")


@dataclass
class Perfil:
    idioma: str                # Whisper y la voz de salida
    moneda: str                # F1 y F2, código ISO como "EUR"
    alergias: list[str]        # F1
    dieta: str | None          # F1, por ejemplo "vegetariana", o None
    presupuesto_plato: float   # F1, en la moneda del perfil
    destino: str               # F3
    dias: int                  # F3
    equipaje: str              # F3, "cabina" o "facturada"

    def __post_init__(self):
        if self.idioma not in IDIOMAS:
            raise ValueError(
                f"idioma «{self.idioma}» no admitido, Unlost habla {', '.join(IDIOMAS)}"
            )
        if self.equipaje not in EQUIPAJES:
            raise ValueError(
                f"equipaje «{self.equipaje}» no válido, tiene que ser {' o '.join(EQUIPAJES)}"
            )
