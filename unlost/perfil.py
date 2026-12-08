"""El perfil del viajero, con solo los campos que lee alguna pieza de Unlost."""

from dataclasses import dataclass

# Idiomas para los que Unlost tiene mensajes. El código ISO vale tal cual
# para Whisper (language) y para gTTS (lang).
IDIOMAS = ("es", "en")
EQUIPAJES = ("cabina", "facturada")


@dataclass
class Perfil:
    idioma: str                # Whisper y la voz de salida
    moneda: str                # la carta, código ISO como "EUR"
    alergias: list[str]        # la carta
    dieta: str | None          # la carta, por ejemplo "vegetariana", o None
    presupuesto_plato: float   # la carta, en la moneda del perfil
    destino: str               # haz la maleta
    dias: int                  # haz la maleta
    equipaje: str              # haz la maleta, "cabina" o "facturada"

    def __post_init__(self):
        if self.idioma not in IDIOMAS:
            raise ValueError(
                f"idioma «{self.idioma}» no admitido, Unlost habla {', '.join(IDIOMAS)}"
            )
        if self.equipaje not in EQUIPAJES:
            raise ValueError(
                f"equipaje «{self.equipaje}» no válido, tiene que ser {' o '.join(EQUIPAJES)}"
            )


# Dos viajeros inventados y muy distintos para la demo. Con la misma carta o
# la misma maleta tienen que salir respuestas distintas.
PERFILES_DEMO = {
    "lucia": Perfil(
        idioma="es",
        moneda="EUR",
        alergias=["gluten"],
        dieta="vegetariana",
        presupuesto_plato=15.0,
        destino="Roma",
        dias=4,
        equipaje="cabina",
    ),
    "tom": Perfil(
        idioma="en",
        moneda="GBP",
        alergias=["frutos secos"],
        dieta=None,
        presupuesto_plato=12.0,
        destino="Lisboa",
        dias=10,
        equipaje="facturada",
    ),
}
