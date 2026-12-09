"""CLIP y DINOv2 convierten una imagen (o un texto, en CLIP) en una lista de
números. Dos cosas parecidas dan listas parecidas, y eso se mide con
`parecido`. CLIP sirve para decir qué es un objeto y DINOv2 para decir si dos
fotos son del mismo objeto. Lo usan el control de seguridad y la cinta."""

import math

# CLIP compara imágenes con textos, así que sirve para poner nombre a un
# recorte. Es el mismo que se usa en la cinta para la descripción de la maleta.
MODELO_CLIP = "openai/clip-vit-base-patch32"
# DINOv2 solo mira imágenes y se fija más en los detalles. En la prueba de
# Colab del 09/12 separó mejor que CLIP un objeto que está de uno que falta.
MODELO_DINO = "facebook/dinov2-small"

_clip = None  # (procesador, modelo), se cargan la primera vez que hacen falta
_dino = None


def _dispositivo():
    import torch

    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def cargar_clip():
    global _clip
    if _clip is None:
        # Import aquí dentro, como en owl.py, para probar sin transformers.
        from transformers import CLIPModel, CLIPProcessor

        procesador = CLIPProcessor.from_pretrained(MODELO_CLIP)
        modelo = CLIPModel.from_pretrained(MODELO_CLIP)
        modelo = modelo.to(_dispositivo())
        modelo.eval()
        _clip = (procesador, modelo)
    return _clip


def cargar_dino():
    global _dino
    if _dino is None:
        from transformers import AutoImageProcessor, AutoModel

        procesador = AutoImageProcessor.from_pretrained(MODELO_DINO)
        modelo = AutoModel.from_pretrained(MODELO_DINO)
        modelo = modelo.to(_dispositivo())
        modelo.eval()
        _dino = (procesador, modelo)
    return _dino


def normalizar(vector: list) -> list:
    """Lo divide por su longitud para que mida 1. Así `parecido` da siempre
    un número entre -1 y 1, sin importar el tamaño de los números."""
    longitud = math.sqrt(sum(x * x for x in vector))
    if longitud == 0:
        return vector
    resultado = []
    for x in vector:
        resultado.append(x / longitud)
    return resultado


def parecido(a: list, b: list) -> float:
    """Similitud coseno de dos vectores normalizados: 1 si son iguales y cerca
    de 0 si no tienen nada que ver."""
    total = 0.0
    for i in range(len(a)):
        total = total + a[i] * b[i]
    return round(total, 3)


def mas_parecido(vector: list, candidatos: list) -> tuple:
    """La posición del candidato que más se parece al vector y su parecido.
    Con una lista vacía da (None, 0.0)."""
    mejor_posicion = None
    mejor = 0.0
    for i in range(len(candidatos)):
        p = parecido(vector, candidatos[i])
        if mejor_posicion is None or p > mejor:
            mejor_posicion = i
            mejor = p
    return mejor_posicion, mejor


def _solo_vector(salida):
    # En transformers 5 CLIP devuelve un objeto con el vector dentro, y en
    # versiones anteriores el vector directamente.
    if hasattr(salida, "pooler_output"):
        return salida.pooler_output[0]
    return salida[0]


def vector_clip_texto(texto: str) -> list:
    import torch

    procesador, modelo = cargar_clip()
    entradas = procesador(text=[texto], return_tensors="pt", padding=True)
    entradas = entradas.to(modelo.device)
    with torch.no_grad():
        vector = _solo_vector(modelo.get_text_features(**entradas))
    return normalizar(vector.tolist())


def vector_clip_imagen(imagen) -> list:
    import torch

    procesador, modelo = cargar_clip()
    entradas = procesador(images=imagen, return_tensors="pt")
    entradas = entradas.to(modelo.device)
    with torch.no_grad():
        vector = _solo_vector(modelo.get_image_features(**entradas))
    return normalizar(vector.tolist())


def vector_dino(imagen) -> list:
    import torch

    procesador, modelo = cargar_dino()
    entradas = procesador(images=imagen, return_tensors="pt")
    entradas = entradas.to(modelo.device)
    with torch.no_grad():
        salida = modelo(**entradas)
    # El primer elemento (el token CLS) resume toda la imagen.
    vector = salida.last_hidden_state[0, 0]
    return normalizar(vector.tolist())
