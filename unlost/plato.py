"""La imagen del plato. Al leer una carta, Unlost guarda los platos verdes con
su número (la pregunta pendiente). Si el viajero dice después un número, SD 3.5
Medium dibuja ese plato a partir de su nombre y su descripción de la carta. La
imagen es orientativa: no cambia ningún color ni dice nada de alérgenos."""

import json
import os
import unicodedata

# Los ajustes de la comparación del 12/12 (cuadernos/comparar_plato.ipynb),
# para que el mismo plato salga siempre igual.
MODELO_PLATO = "stabilityai/stable-diffusion-3.5-medium"
PASOS = 40
GUIA = 4.5
LADO = 512
SEMILLA = 0

FRASES_PLATO = {
    "es": {
        "pregunta": "Si quieres ver cómo es alguno, dime su número.",
        "dibujado": "Así suele ser {nombre}. Es una imagen orientativa: lo que lleva lo dice la carta. "
                    "Si quieres ver otro, dime su número.",
        "no_esta": "No hay ningún plato con el número {numero}. Dime uno del 1 al {maximo}.",
        "fallo": "No he podido dibujar el plato. Pregúntale al camarero cómo es.",
        "rotulo": "Imagen orientativa",
    },
    "en": {
        "pregunta": "If you want to see what one looks like, tell me its number.",
        "dibujado": "This is what {nombre} usually looks like. It's only an illustration: the menu says what's in it. "
                    "If you want to see another one, tell me its number.",
        "no_esta": "There's no dish with number {numero}. Tell me one from 1 to {maximo}.",
        "fallo": "I couldn't draw the dish. Ask the waiter what it's like.",
        "rotulo": "Illustrative image",
    },
}


def sin_alergenos(texto: str) -> str:
    """Quita los paréntesis que solo llevan números de alérgenos («pecorino (7)»
    da «pecorino»). Qwen3-VL los copia en la descripción, y al modelo que
    dibuja no le dicen nada (Colab, 12/12)."""
    limpio = ""
    i = 0
    while i < len(texto):
        cierre = texto.find(")", i)
        if texto[i] == "(" and cierre != -1:
            dentro = texto[i + 1:cierre]
            solo_numeros = dentro.strip() != ""
            for letra in dentro:
                if not (letra.isdigit() or letra == "," or letra == " "):
                    solo_numeros = False
            if solo_numeros:
                i = cierre + 1
                continue
        limpio = limpio + texto[i]
        i = i + 1
    return " ".join(limpio.split())


def frase_del_plato(nombre: str, descripcion: str) -> str:
    """Lo que se le pide al modelo. Es la frase de la comparación, así que lo
    que salió allí vale para Unlost. Los « · » de la descripción separan cosas
    distintas y se cambian por comas."""
    final = ". Food photography of the dish served on a plate in a restaurant."
    descripcion = sin_alergenos(descripcion)
    if descripcion:
        return nombre + ", " + descripcion.replace(" · ", ", ") + final
    return nombre + final


# Los números del 1 al 10 dichos con palabras, sin tildes. «Un» y «una» no
# están porque casi siempre son artículos («quiero ver una foto»).
NUMEROS_EN_PALABRAS = {
    "uno": 1, "primero": 1, "primera": 1, "primer": 1, "one": 1, "first": 1,
    "dos": 2, "segundo": 2, "segunda": 2, "two": 2, "second": 2,
    "tres": 3, "tercero": 3, "tercera": 3, "tercer": 3, "three": 3, "third": 3,
    "cuatro": 4, "cuarto": 4, "cuarta": 4, "four": 4, "fourth": 4,
    "cinco": 5, "quinto": 5, "quinta": 5, "five": 5, "fifth": 5,
    "seis": 6, "sexto": 6, "sexta": 6, "six": 6, "sixth": 6,
    "siete": 7, "septimo": 7, "septima": 7, "seven": 7, "seventh": 7,
    "ocho": 8, "octavo": 8, "octava": 8, "eight": 8, "eighth": 8,
    "nueve": 9, "noveno": 9, "novena": 9, "nine": 9, "ninth": 9,
    "diez": 10, "decimo": 10, "decima": 10, "ten": 10, "tenth": 10,
}


def _palabras(texto: str) -> list[str]:
    """Las palabras del texto en minúsculas y sin tildes («El 2º.» da ["el", "2o"])."""
    sin_tildes = ""
    for letra in unicodedata.normalize("NFKD", texto.lower()):
        if not unicodedata.combining(letra):
            sin_tildes = sin_tildes + letra
    limpio = ""
    for letra in sin_tildes:
        if letra.isalnum():
            limpio = limpio + letra
        else:
            limpio = limpio + " "
    return limpio.split()


def numero_dicho(oido: str) -> int | None:
    """El número que dice el viajero en lo que oye Whisper, o None. Primero se
    buscan cifras («El 2.», «2º», «2nd») y después palabras («el segundo»,
    «the second one»), porque Whisper escribe a veces una cosa y a veces otra."""
    palabras = _palabras(oido)
    for palabra in palabras:
        cifras = ""
        for letra in palabra:
            if not letra.isdigit():
                break
            cifras = cifras + letra
        if cifras:
            return int(cifras)
    for palabra in palabras:
        if palabra in NUMEROS_EN_PALABRAS:
            return NUMEROS_EN_PALABRAS[palabra]
    return None


# La pregunta pendiente se guarda en un archivo hasta la petición siguiente,
# igual que la bandeja del control.
ARCHIVO_PENDIENTE = "carta_pendiente.json"


def ruta_pendiente(carpeta: str) -> str:
    return os.path.join(carpeta, ARCHIVO_PENDIENTE)


def guardar_pendiente(verdes: list[dict], carpeta: str) -> None:
    """Guarda los verdes de la carta, cada uno con su número, su nombre y su descripción."""
    os.makedirs(carpeta, exist_ok=True)
    with open(ruta_pendiente(carpeta), "w", encoding="utf-8") as archivo:
        json.dump({"platos": verdes}, archivo, ensure_ascii=False)


def leer_pendiente(carpeta: str):
    """Los verdes de la última carta, o None si no hay pregunta pendiente."""
    if not os.path.exists(ruta_pendiente(carpeta)):
        return None
    with open(ruta_pendiente(carpeta), encoding="utf-8") as archivo:
        return json.load(archivo)["platos"]


def borrar_pendiente(carpeta: str) -> None:
    if os.path.exists(ruta_pendiente(carpeta)):
        os.remove(ruta_pendiente(carpeta))


def numero_del_plato(plato: dict) -> int:
    """Para ordenar los platos pendientes por su número."""
    return plato["numero"]


def plato_con_numero(verdes: list[dict], numero: int):
    for plato in verdes:
        if plato["numero"] == numero:
            return plato
    return None


def rotular(imagen, texto: str):
    """Una franja negra abajo con el texto en blanco, para que la imagen diga
    ella misma que es orientativa aunque se vea sin la voz."""
    from PIL import ImageDraw, ImageFont

    alto_franja = imagen.height // 10
    dibujo = ImageDraw.Draw(imagen)
    dibujo.rectangle((0, imagen.height - alto_franja, imagen.width, imagen.height), fill=(0, 0, 0))
    letra = ImageFont.load_default(size=alto_franja // 2)
    dibujo.text((alto_franja // 2, imagen.height - alto_franja * 3 // 4), texto, fill=(255, 255, 255), font=letra)
    return imagen


def dibujar_con_sd35(frase: str):
    """La imagen que dibuja SD 3.5 Medium y los segundos de carga y de dibujo.
    Va sin el codificador T5 porque con él se acaba la RAM del Colab gratuito
    (decisiones.md, 12/12), y entera en la GPU (7,4 GB), que cabe porque
    Qwen3-VL ya ha soltado la suya. Se libera al acabar, también si falla."""
    import gc
    import time

    import torch
    from diffusers import StableDiffusion3Pipeline

    tubo = None
    try:
        inicio = time.perf_counter()
        tubo = StableDiffusion3Pipeline.from_pretrained(
            MODELO_PLATO, text_encoder_3=None, tokenizer_3=None, torch_dtype=torch.float16).to("cuda")
        cargado = time.perf_counter()
        generador = torch.Generator("cpu").manual_seed(SEMILLA)
        imagen = tubo(frase, height=LADO, width=LADO, num_inference_steps=PASOS, guidance_scale=GUIA,
                      generator=generador).images[0]
        tiempos = {"carga_s": round(cargado - inicio, 1), "dibujo_s": round(time.perf_counter() - cargado, 1)}
        return imagen, tiempos
    finally:
        del tubo
        gc.collect()
        torch.cuda.empty_cache()
