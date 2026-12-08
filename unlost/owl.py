"""OWLv2, el detector de vocabulario abierto. Busca en una foto lo que se le
pida por texto («a wallet», «a suitcase») o por imagen (el recorte de un
objeto). Lo usan el control de seguridad y la cinta."""

from dataclasses import dataclass

# El YOLO del notebook de la asignatura solo conoce las 80 clases de COCO y no
# tiene cartera, llaves ni cargador. OWLv2 busca lo que se le escriba.
MODELO_OWL = "google/owlv2-base-patch16-ensemble"

_owl = None  # (procesador, modelo), se carga la primera vez que hace falta


@dataclass
class Deteccion:
    nombre: str          # el texto que se buscó, por ejemplo «a wallet»
    puntuacion: float    # de 0 a 1
    caja: tuple          # (x0, y0, x1, y1) en píxeles de la foto


def cargar_owl():
    global _owl
    if _owl is None:
        # Import aquí dentro para que el resto de Unlost se pueda usar y probar
        # en un equipo sin transformers ni GPU.
        import torch
        from transformers import Owlv2ForObjectDetection, Owlv2Processor

        dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
        procesador = Owlv2Processor.from_pretrained(MODELO_OWL)
        modelo = Owlv2ForObjectDetection.from_pretrained(MODELO_OWL).to(dispositivo).eval()
        _owl = (procesador, modelo)
    return _owl


def caja_en_pixeles(caja, lado: int) -> tuple:
    """Pasa una caja de OWLv2 (centro, ancho y alto, de 0 a 1) a esquinas en
    píxeles. OWLv2 rellena la foto hasta hacerla cuadrada, así que la escala es
    el lado mayor de la foto, también en las apaisadas."""
    cx, cy, ancho, alto = caja
    return (
        round((cx - ancho / 2) * lado),
        round((cy - alto / 2) * lado),
        round((cx + ancho / 2) * lado),
        round((cy + alto / 2) * lado),
    )


def mejor_caja(puntuaciones: list, cajas: list, lado: int) -> tuple:
    """La caja que más se parece al recorte, con su puntuación."""
    mejor = max(range(len(puntuaciones)), key=lambda i: puntuaciones[i])
    return round(puntuaciones[mejor], 3), caja_en_pixeles(cajas[mejor], lado)


def detectar(imagen, textos: list, umbral: float = 0.2) -> list:
    """OWLv2 por texto. Todo lo que encuentra de la lista con al menos el umbral."""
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
    """OWLv2 por imagen. Dónde está en la foto lo que se ve en el recorte y
    cuánto se parece, de 0 a 1."""
    import torch

    procesador, modelo = cargar_owl()
    entradas = procesador(images=imagen, query_images=recorte, return_tensors="pt").to(modelo.device)
    with torch.no_grad():
        salida = modelo.image_guided_detection(**entradas)
    # La puntuación sin reescalar. post_process_image_guided_detection la
    # reescala para que la mejor caja dé siempre 1, también cuando el objeto
    # no está, y entonces no serviría para decir si falta. Probado el 08/12 con
    # fotos de COCO, el mando dio 1,00 en su foto y 0,63 en una sin mando.
    puntuaciones = torch.sigmoid(salida.logits[0, :, 0]).tolist()
    return mejor_caja(puntuaciones, salida.target_pred_boxes[0].tolist(), max(imagen.size))
