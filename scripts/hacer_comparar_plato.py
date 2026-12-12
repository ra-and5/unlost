"""Genera cuadernos/comparar_plato.ipynb, que compara en Colab los modelos de
difusión candidatos para dibujar el plato. No se entrega: su resultado va a
docs/decisiones.md y al anexo de la carta.

Uso: python scripts/hacer_comparar_plato.py

Los platos son los 7 de la carta preparada tal como los leyó Qwen3-VL
(tests/carta_preparada_qwen.json), para que cada modelo reciba lo mismo que
recibirá en Unlost.
"""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "cuadernos" / "comparar_plato.ipynb"
LEIDO = RAIZ / "tests" / "carta_preparada_qwen.json"


def celda(tipo: str, texto: str) -> dict:
    c = {"cell_type": tipo, "metadata": {}, "source": texto.strip("\n").splitlines(keepends=True)}
    if tipo == "code":
        c.update(execution_count=None, outputs=[])
    return c


def platos() -> list[dict]:
    leido = json.loads(LEIDO.read_text(encoding="utf-8"))
    return [{"nombre": p["nombre"], "descripcion": p["descripcion"]} for p in leido["platos"]]


INTRO = """
# Unlost · comparar los modelos que dibujan el plato

No se entrega. Pasa los mismos 7 platos de la carta preparada por los tres modelos de difusión candidatos y mide, para cada uno, lo que tarda en cargar, lo que tarda por imagen y la memoria de GPU que ocupa. Al final junta todas las imágenes en una cuadrícula para valorarlas a ojo. Se genera con `scripts/hacer_comparar_plato.py` y hay que ejecutarlo con GPU (T4).

| Modelo | Por qué está | Ajustes (los de su ficha) |
|---|---|---|
| SD-Turbo | El más rápido. SD 2.1 destilado a 1 paso | 1 paso, sin guía |
| SDXL-Turbo | Término medio. SDXL destilado | 1 paso, sin guía, VAE corregido para fp16 |
| SD 3.5 Medium | El que mejor entiende el texto (MMDiT-X, 2.500 millones) | 40 pasos, guía 4,5, el codificador T5 en 8 bits |

Las mismas condiciones para los tres: 512×512, la misma frase por plato y la misma semilla. SD 3.5 Medium necesita haber aceptado su licencia en Hugging Face y el secreto `HF_TOKEN` en Colab con acceso desde el cuaderno.
"""

INSTALAR = """
!pip install -q diffusers accelerate "transformers>=4.57" sentencepiece protobuf bitsandbytes
"""

TOKEN = """
# Comprueba que Colab da el token, sin enseñarlo.
from huggingface_hub import get_token

print("Token de Hugging Face encontrado" if get_token() else "Falta el secreto HF_TOKEN con acceso desde el cuaderno: SD 3.5 Medium fallará")
"""


def datos() -> str:
    return f'''
# Los platos tal como los leyó Qwen3-VL de la carta preparada.
PLATOS = {json.dumps(platos(), ensure_ascii=False, indent=1)}

SEMILLA = 0
LADO = 512


def frase(plato):
    """La misma frase para los tres modelos: el nombre y la descripción de la carta, y cómo es la foto."""
    descripcion = plato["descripcion"].replace(" · ", ", ")
    return f"{{plato['nombre']}}, {{descripcion}}. Food photography of the dish served on a plate in a restaurant."


for plato in PLATOS:
    print(frase(plato))
'''


PROBAR = '''
import gc
import os
import time

import torch
from diffusers import AutoencoderKL, AutoPipelineForText2Image, StableDiffusion3Pipeline
from transformers import BitsAndBytesConfig, T5EncoderModel


def cargar_sd_turbo():
    return AutoPipelineForText2Image.from_pretrained(
        "stabilityai/sd-turbo", torch_dtype=torch.float16, variant="fp16").to("cuda")


def cargar_sdxl_turbo():
    # El VAE original de SDXL da imágenes negras en fp16. Este es el corregido.
    vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
    return AutoPipelineForText2Image.from_pretrained(
        "stabilityai/sdxl-turbo", vae=vae, torch_dtype=torch.float16, variant="fp16").to("cuda")


def cargar_sd35_medium():
    # El codificador T5 ocupa unos 9,5 GB en fp16 y no cabe con lo demás, así que va en 8 bits.
    repo = "stabilityai/stable-diffusion-3.5-medium"
    t5 = T5EncoderModel.from_pretrained(repo, subfolder="text_encoder_3", torch_dtype=torch.float16,
                                        quantization_config=BitsAndBytesConfig(load_in_8bit=True))
    tubo = StableDiffusion3Pipeline.from_pretrained(repo, text_encoder_3=t5, torch_dtype=torch.float16)
    tubo.enable_model_cpu_offload()
    return tubo


MODELOS = {
    "SD-Turbo": (cargar_sd_turbo, {"num_inference_steps": 1, "guidance_scale": 0.0}),
    "SDXL-Turbo": (cargar_sdxl_turbo, {"num_inference_steps": 1, "guidance_scale": 0.0}),
    "SD 3.5 Medium": (cargar_sd35_medium, {"num_inference_steps": 40, "guidance_scale": 4.5}),
}


def probar(nombre):
    """Carga el modelo, dibuja los 7 platos, mide y lo suelta. Si algo falla, se apunta y se sigue."""
    cargar, ajustes = MODELOS[nombre]
    carpeta = f"salidas/plato/{nombre}"
    os.makedirs(carpeta, exist_ok=True)
    resultado = {"modelo": nombre, "ajustes": ajustes, "error": None, "tiempos_s": [], "imagenes": []}
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    tubo = None
    try:
        inicio = time.time()
        tubo = cargar()
        resultado["carga_s"] = round(time.time() - inicio, 1)
        for i, plato in enumerate(PLATOS, start=1):
            generador = torch.Generator("cpu").manual_seed(SEMILLA)
            inicio = time.time()
            imagen = tubo(frase(plato), height=LADO, width=LADO, generator=generador, **ajustes).images[0]
            resultado["tiempos_s"].append(round(time.time() - inicio, 1))
            ruta = f"{carpeta}/{i}.png"
            imagen.save(ruta)
            resultado["imagenes"].append(ruta)
    except Exception as error:
        resultado["error"] = f"{type(error).__name__}: {error}"[:300]
    resultado["memoria_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 1)
    del tubo
    gc.collect()
    torch.cuda.empty_cache()
    print(resultado)
    return resultado
'''

EJECUTAR = '''
RESULTADOS = [probar(nombre) for nombre in MODELOS]
'''

RESUMEN = '''
import json

from PIL import Image, ImageDraw

print("| Modelo | Carga (s) | Por imagen (s, la 1.ª aparte) | Memoria GPU (GB) | Error |")
print("|---|---|---|---|---|")
for r in RESULTADOS:
    t = r["tiempos_s"]
    resto = f"{sum(t[1:]) / len(t[1:]):.1f}" if len(t) > 1 else "-"
    primera = t[0] if t else "-"
    print(f"| {r['modelo']} | {r.get('carga_s', '-')} | {resto} (1.ª: {primera}) | {r['memoria_gb']} | {r['error'] or ''} |")

with open("salidas/plato/resultados.json", "w", encoding="utf-8") as archivo:
    json.dump(RESULTADOS, archivo, ensure_ascii=False, indent=1)

# Cuadrícula: una fila por plato y una columna por modelo.
MINI = 256
cuadricula = Image.new("RGB", (220 + MINI * len(RESULTADOS), 30 + MINI * len(PLATOS)), "white")
dibujo = ImageDraw.Draw(cuadricula)
for c, r in enumerate(RESULTADOS):
    dibujo.text((220 + c * MINI + 8, 8), r["modelo"], fill="black")
    for f, ruta in enumerate(r["imagenes"]):
        cuadricula.paste(Image.open(ruta).resize((MINI, MINI)), (220 + c * MINI, 30 + f * MINI))
for f, plato in enumerate(PLATOS):
    dibujo.text((8, 30 + f * MINI + MINI // 2), f"{f + 1}. {plato['nombre']}", fill="black")
cuadricula.save("salidas/plato/cuadricula.png")
display(cuadricula)
'''

VALORAR = """
## Cómo valorar las imágenes

Para cada plato y cada modelo, dos preguntas, y se apunta en `docs/decisiones.md`:

1. **¿Se reconoce el plato?** Sí, más o menos o no. Por ejemplo, que los carciofi alla giudia parezcan alcachofas fritas y no otra cosa.
2. **¿Pinta algo que la carta no dice?** Sobre todo carne en un plato vegetariano o un ingrediente de alergia. Es lo peligroso, porque la imagen es orientativa y no puede contradecir a la carta.

Junto con el tiempo y la memoria, eso decide el modelo. Descarga `salidas/plato/cuadricula.png` y `salidas/plato/resultados.json` para guardarlos.
"""


def construir() -> dict:
    celdas = [celda("markdown", INTRO), celda("code", INSTALAR), celda("code", TOKEN), celda("code", datos()),
              celda("code", PROBAR), celda("code", EJECUTAR), celda("code", RESUMEN), celda("markdown", VALORAR)]
    metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                "language_info": {"name": "python"}, "accelerator": "GPU"}
    return {"cells": celdas, "metadata": metadata, "nbformat": 4, "nbformat_minor": 4}


if __name__ == "__main__":
    SALIDA.write_text(json.dumps(construir(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Cuaderno escrito en {SALIDA}")
