"""OWLv2, el detector de vocabulario abierto. Dice dónde hay objetos en una
foto a partir de una lista de textos («a wallet», «a suitcase»). Lo usan el
control de seguridad y la cinta. Qué es cada objeto lo dice CLIP y si dos
objetos son el mismo lo dice DINOv2, los dos en vectores.py."""

from dataclasses import dataclass

# El YOLO del notebook de la asignatura solo conoce las 80 clases de COCO y no
# tiene cartera, llaves ni cargador. OWLv2 busca lo que se le escriba.
MODELO_OWL = "google/owlv2-base-patch16-ensemble"

# Una caja que ocupa más de esta parte de la foto no es un objeto, es la
# bandeja entera o media bandeja. En la prueba de Colab salían varias.
AREA_MAXIMA = 0.25
# Si dos cajas se solapan más que esto, son el mismo objeto visto dos veces.
SOLAPE_MAXIMO = 0.5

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

        if torch.cuda.is_available():
            dispositivo = "cuda"
        else:
            dispositivo = "cpu"
        procesador = Owlv2Processor.from_pretrained(MODELO_OWL)
        modelo = Owlv2ForObjectDetection.from_pretrained(MODELO_OWL)
        modelo = modelo.to(dispositivo)
        modelo.eval()
        _owl = (procesador, modelo)
    return _owl


def detectar(imagen, textos: list, umbral: float = 0.15) -> list:
    """OWLv2 por texto. Todo lo que encuentra de la lista con al menos el
    umbral, sin limpiar: un mismo objeto puede salir en varias cajas."""
    import torch

    procesador, modelo = cargar_owl()
    entradas = procesador(text=[textos], images=imagen, return_tensors="pt")
    entradas = entradas.to(modelo.device)
    with torch.no_grad():
        salida = modelo(**entradas)

    # OWLv2 rellena la foto hasta hacerla cuadrada, así que las cajas se pasan
    # a píxeles con el lado mayor, también en las fotos apaisadas.
    lado = max(imagen.size)
    resultado = procesador.post_process_grounded_object_detection(
        outputs=salida, threshold=umbral, target_sizes=[(lado, lado)]
    )[0]

    detecciones = []
    for i in range(len(resultado["scores"])):
        nombre = textos[int(resultado["labels"][i])]
        puntuacion = round(float(resultado["scores"][i]), 3)
        caja = []
        for valor in resultado["boxes"][i].tolist():
            caja.append(round(valor))
        detecciones.append(Deteccion(nombre, puntuacion, tuple(caja)))
    return detecciones


def area(caja: tuple) -> int:
    return (caja[2] - caja[0]) * (caja[3] - caja[1])


def solape(a: tuple, b: tuple) -> float:
    """Qué parte de la caja más pequeña queda dentro de la otra, de 0 a 1. Se
    usa la pequeña y no la unión de las dos porque OWLv2 da a veces una caja
    para el móvil entero y otra solo para la cámara, y es el mismo objeto."""
    x0 = max(a[0], b[0])
    y0 = max(a[1], b[1])
    x1 = min(a[2], b[2])
    y1 = min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return (x1 - x0) * (y1 - y0) / min(area(a), area(b))


def puntuacion_de(deteccion: Deteccion) -> float:
    return deteccion.puntuacion


def limpiar(detecciones: list, ancho: int, alto: int) -> list:
    """Una caja por objeto. Se recorren de más a menos puntuación y se quitan
    las que ocupan demasiada foto y las que se solapan con una ya elegida. En
    la prueba de Colab del 09/12 pasaron de 28 cajas a 8."""
    ordenadas = sorted(detecciones, key=puntuacion_de, reverse=True)
    buenas = []
    for deteccion in ordenadas:
        if area(deteccion.caja) > AREA_MAXIMA * ancho * alto:
            continue
        repetida = False
        for buena in buenas:
            if solape(deteccion.caja, buena.caja) > SOLAPE_MAXIMO:
                repetida = True
        if not repetida:
            buenas.append(deteccion)
    return buenas
