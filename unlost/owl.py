from dataclasses import dataclass

MODELO_OWL = "google/owlv2-base-patch16-ensemble"

_owl = None


@dataclass
class Deteccion:
    nombre: str
    puntuacion: float
    caja: tuple


def cargar_owl():
    global _owl
    if _owl is None:
        import torch
        from transformers import Owlv2ForObjectDetection, Owlv2Processor

        dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
        procesador = Owlv2Processor.from_pretrained(MODELO_OWL)
        modelo = Owlv2ForObjectDetection.from_pretrained(MODELO_OWL).to(dispositivo).eval()
        _owl = (procesador, modelo)
    return _owl


def caja_en_pixeles(caja, lado: int) -> tuple:
    cx, cy, ancho, alto = caja
    return (
        round((cx - ancho / 2) * lado),
        round((cy - alto / 2) * lado),
        round((cx + ancho / 2) * lado),
        round((cy + alto / 2) * lado),
    )


def mejor_caja(puntuaciones: list, cajas: list, lado: int) -> tuple:
    mejor = max(range(len(puntuaciones)), key=lambda i: puntuaciones[i])
    return round(puntuaciones[mejor], 3), caja_en_pixeles(cajas[mejor], lado)


def detectar(imagen, textos: list, umbral: float = 0.2) -> list:
    import torch

    procesador, modelo = cargar_owl()
    entradas = procesador(text=[textos], images=imagen, return_tensors="pt").to(modelo.device)
    with torch.no_grad():
        salida = modelo(**entradas)
    lado = max(imagen.size)
    resultado = procesador.post_process_grounded_object_detection(
        outputs=salida, threshold=umbral, target_sizes=[(lado, lado)]
    )[0]
    return [
        Deteccion(textos[etiqueta], round(float(puntuacion), 3), tuple(round(c) for c in caja.tolist()))
        for puntuacion, etiqueta, caja in zip(resultado["scores"], resultado["labels"], resultado["boxes"])
    ]


def buscar(imagen, recorte) -> tuple:
    import torch

    procesador, modelo = cargar_owl()
    entradas = procesador(images=imagen, query_images=recorte, return_tensors="pt").to(modelo.device)
    with torch.no_grad():
        salida = modelo.image_guided_detection(**entradas)
    puntuaciones = torch.sigmoid(salida.logits[0, :, 0]).tolist()
    return mejor_caja(puntuaciones, salida.target_pred_boxes[0].tolist(), max(imagen.size))
