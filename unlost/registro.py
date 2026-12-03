"""El registro de peticiones, una línea JSON por cada petición que Unlost responde."""

import json

RUTA_REGISTRO = "registro.jsonl"


def registrar(entrada: dict, ruta: str = RUTA_REGISTRO) -> None:
    # Se abre en modo añadir para conservar las líneas anteriores, y sin
    # ensure_ascii para que las tildes y la ñ se lean tal cual en el archivo.
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(entrada, ensure_ascii=False) + "\n")
