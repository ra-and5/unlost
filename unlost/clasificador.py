"""Qué funcionalidad pide el viajero. El LLM da la seguridad de cada opción y
el código decide con un umbral y un margen."""

from dataclasses import dataclass

FUNCIONALIDADES = ("carta", "timo", "maleta")
OPCIONES = FUNCIONALIDADES + ("ninguna",)

# Por debajo del umbral, la opción más segura no se da por buena. Si las dos
# primeras están a menos del margen, la frase vale para las dos. Como las
# cuatro seguridades suman 1, el umbral tiene que quedar por debajo de 0,6
# para que el margen decida algo. Se ajustan en Colab con frases de ejemplo.
UMBRAL = 0.5
MARGEN = 0.2


@dataclass
class Decision:
    eleccion: str              # carta, timo, maleta, ninguna o duda
    motivo: str                # por qué, en una frase, para el registro
    candidatas: tuple = ()     # si es duda, las dos funcionalidades entre las que pregunta


def _dos_funcionalidades_mas_probables(seguridades: dict) -> tuple:
    ordenadas = sorted(FUNCIONALIDADES, key=lambda f: seguridades.get(f, 0.0), reverse=True)
    return tuple(ordenadas[:2])


def decidir(seguridades: dict) -> Decision:
    candidatas = _dos_funcionalidades_mas_probables(seguridades)

    desconocidas = set(seguridades) - set(OPCIONES)
    if desconocidas:
        return Decision("duda", f"el modelo devolvió opciones desconocidas {sorted(desconocidas)}", candidatas)

    ordenadas = sorted(OPCIONES, key=lambda o: seguridades.get(o, 0.0), reverse=True)
    primera, segunda = ordenadas[0], ordenadas[1]
    s1, s2 = seguridades.get(primera, 0.0), seguridades.get(segunda, 0.0)

    if s1 < UMBRAL:
        return Decision("duda", f"{primera} con {s1:.2f}, por debajo del umbral {UMBRAL}", candidatas)
    if s1 - s2 < MARGEN:
        return Decision(
            "duda",
            f"{primera} con {s1:.2f} y {segunda} con {s2:.2f}, a menos del margen {MARGEN}",
            candidatas,
        )
    return Decision(primera, f"{primera} con {s1:.2f}, por encima del umbral {UMBRAL}")
