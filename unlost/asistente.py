"""El asistente. Oye al viajero, decide qué pide, le contesta en voz alta y deja
registro de todo."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from unlost.cambio import cambio, importe, pedir_a_la_web, precio_convertido
from unlost.carta import FRASES, GRIS, pintar, preguntas_camarero, recomendacion, tipicos_con_qwen
from unlost.clasificador import MODELO_LLM, decidir, mensaje, puntuar_opciones
from unlost.donde import FRASES_DONDE, MODELO_GEO, duda, frase_del_sitio, nombre_del_punto, pedir_nombre, pintar_mapa, puntos_geoclip
from unlost.frases_carta import aplicar_leyenda, es_de_la_leyenda, idioma_de_las_frases, leer_frases, leer_notas, leyenda_de_alergenos
from unlost.imagen import Marca, marcar
from unlost.lectura_carta import agrupar_platos, en_renglones, leer_texto, moneda_de_la_carta, notas_generales, por_que_no_vale
from unlost.perfil import Perfil
from unlost.registro import RUTA_REGISTRO, registrar
from unlost.voz import MODELO_VOZ, MODELO_WHISPER, hablar, transcribir

CARPETA_SALIDAS = "salidas"


@dataclass
class Respuesta:
    oido: str            # lo que entendió Whisper
    eleccion: str        # una funcionalidad, ninguna o duda
    texto: str           # lo que contesta Unlost
    audio: str | None    # ruta del mp3 con la respuesta hablada
    imagen_respuesta: str | None = None  # ruta de la foto marcada o del mapa, si lo hay


def ruta_salida(audio: str, extension: str, carpeta: str = CARPETA_SALIDAS, imagen: str | None = None) -> str:
    """Dónde se guarda una salida de la petición. Lleva el nombre del audio de
    entrada, y el de la imagen si la hay, para saber de qué ejemplo es y que una
    petición no pise a otra, aunque la misma pregunta se haga con varias cartas."""
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    nombre = Path(audio).stem + (f"_{Path(imagen).stem}" if imagen else "")
    return str(Path(carpeta) / f"{nombre}.{extension}")


@dataclass
class ModelosCarta:
    """Los modelos de la carta. Por defecto los de verdad, y en los tests unos de mentira."""
    leer: object = leer_texto
    tipicos: object = tipicos_con_qwen
    pedir_cambio: object = pedir_a_la_web


def ver_carta(audio: str, imagen: str, perfil: Perfil, modelos: ModelosCarta, carpeta_salidas: str) -> tuple[str, str | None, dict]:
    """La carta sin sustos. Devuelve lo que dice Unlost, la ruta de la foto
    marcada y lo que va al registro."""
    frases = FRASES[perfil.idioma]
    try:
        lineas = en_renglones(modelos.leer(imagen))
    except Exception as error:
        lineas, fallo = [], f"el OCR falló, {type(error).__name__}: {error}"
    else:
        fallo = por_que_no_vale(lineas)
    if fallo:
        return frases["no_vale"], None, {"foto_no_vale": fallo}

    de_los_platos = [l for l in lineas if not es_de_la_leyenda(l.texto)]
    platos, metodo = agrupar_platos(de_los_platos)
    notas = notas_generales(de_los_platos, platos)
    # Lo que dice cada plato lo lee el código: frases, notas y leyenda.
    leer_frases(platos, perfil)
    leer_notas(platos, notas, perfil)
    leyenda = leyenda_de_alergenos(lineas, perfil)
    aplicar_leyenda(platos, leyenda)
    idioma_carta = idioma_de_las_frases([p.texto for p in platos] + notas)
    moneda = moneda_de_la_carta(lineas)
    cambio_ = cambio(moneda, perfil.moneda, modelos.pedir_cambio) if moneda else None
    pintar(platos, perfil, cambio_)

    marcas, registro_platos = [], []
    for plato in platos:
        precio = ""
        if plato.precio is not None:
            precio = precio_convertido(plato.precio, moneda, cambio_, perfil.idioma) if moneda else importe(plato.precio, "", perfil.idioma).strip()
        preguntas = preguntas_camarero(plato, perfil, idioma_carta or "") if plato.color == GRIS else []
        etiqueta = "? " + " / ".join(preguntas) if plato.color == GRIS else precio
        if plato.caja:
            marcas.append(Marca(plato.caja, plato.color, etiqueta))
        registro_platos.append({"nombre": plato.nombre, "precio": precio or None, "color": plato.color,
                                "motivo": plato.motivo, "citas": plato.citas, "preguntas": preguntas})

    texto = recomendacion(platos, perfil, cambio_, moneda, modelos.tipicos, idioma_carta)
    if moneda is None and any(p.precio is not None for p in platos):
        texto += frases["sin_moneda"]
    foto = marcar(imagen, marcas, ruta_salida(audio, "jpg", carpeta_salidas, imagen))
    registro = {
        "metodo_platos": metodo,
        "idioma_carta": idioma_carta,
        "moneda_carta": moneda,
        "leyenda": {alergia: entrada for alergia, (_, entrada) in leyenda.items()},
        "cambio": {"origen": cambio_.origen, "fecha": cambio_.fecha, "tipo": cambio_.tipo} if cambio_ else None,
        "platos": registro_platos,
        "foto_no_vale": None,
    }
    return texto, foto, registro


@dataclass
class ModelosDonde:
    """GeoCLIP, Nominatim y el mapa. Por defecto los de verdad, y en los tests unos de mentira."""
    puntos: object = puntos_geoclip
    pedir_nombre: object = pedir_nombre
    pintar: object = pintar_mapa


def ver_donde(audio: str, imagen: str, perfil: Perfil, modelos: ModelosDonde, carpeta_salidas: str) -> tuple[str, str | None, dict]:
    """¿Dónde estoy? Devuelve lo que dice Unlost, la ruta del mapa y lo que va al registro."""
    puntos = modelos.puntos(imagen)
    dudo, lejos, motivo = duda(puntos)
    ciudad = zona = error_nombre = None
    if dudo:
        texto = FRASES_DONDE[perfil.idioma]["duda"]
    else:
        ciudad, zona, error_nombre = nombre_del_punto(puntos[0][0], puntos[0][1], perfil.idioma, modelos.pedir_nombre)
        texto = frase_del_sitio(ciudad, zona, perfil.idioma)
    # El mapa sale también cuando duda, para que se vea por qué. Sin red no hay
    # mapa, pero la respuesta sale igual.
    mapa = error_mapa = None
    try:
        mapa = modelos.pintar(puntos, ruta_salida(audio, "png", carpeta_salidas, imagen))
    except Exception as error:
        error_mapa = f"{type(error).__name__}: {error}"
    registro = {
        "modelo": MODELO_GEO,
        "puntos": [{"lat": lat, "lon": lon, "probabilidad": p} for lat, lon, p in puntos],
        "distancia_max_km": round(lejos, 1),
        "duda": dudo,
        "motivo": motivo,
        "ciudad": ciudad,
        "zona": zona,
        "error_nombre": error_nombre,
        "mapa": mapa,
        "error_mapa": error_mapa,
    }
    return texto, mapa, registro


def atender(
    audio: str,
    perfil: Perfil,
    imagen: str | None = None,
    transcribir=transcribir,
    puntuar=puntuar_opciones,
    hablar=hablar,
    ruta_registro: str = RUTA_REGISTRO,
    carpeta_salidas: str = CARPETA_SALIDAS,
    modelos_carta: ModelosCarta | None = None,
    modelos_donde: ModelosDonde | None = None,
) -> Respuesta:
    # imagen es la ruta de lo que ven las gafas, una foto o un vídeo. Cada
    # funcionalidad decide cómo leerla.
    # Los modelos llegan como argumentos para que los tests puedan pasar unos
    # de mentira. Por defecto son los de verdad.
    oido = transcribir(audio, perfil.idioma)
    seguridades = puntuar(oido)
    decision = decidir(seguridades)
    foto, registro_carta, registro_donde = None, None, None
    if decision.eleccion == "carta":
        if imagen is None:
            texto = FRASES[perfil.idioma]["sin_foto"]
        else:
            texto, foto, registro_carta = ver_carta(audio, imagen, perfil, modelos_carta or ModelosCarta(), carpeta_salidas)
    elif decision.eleccion == "donde":
        if imagen is None:
            texto = FRASES_DONDE[perfil.idioma]["sin_foto"]
        else:
            texto, foto, registro_donde = ver_donde(audio, imagen, perfil, modelos_donde or ModelosDonde(), carpeta_salidas)
    else:
        texto = mensaje(decision, perfil.idioma)
    # gTTS necesita internet. Si falla, Unlost devuelve el texto igualmente y
    # apunta por qué no hubo voz, en vez de perder la respuesta entera.
    error_voz = None
    try:
        ruta_audio = hablar(texto, perfil.idioma, ruta_salida(audio, "mp3", carpeta_salidas, imagen))
    except Exception as error:
        ruta_audio = None
        error_voz = f"{type(error).__name__}: {error}"

    registrar(
        {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "audio": audio,
            "imagen": imagen,
            "oido": oido,
            "idioma": perfil.idioma,
            "eleccion": decision.eleccion,
            "seguridades": {o: round(s, 3) for o, s in seguridades.items()},
            "modelos": {
                "transcripcion": f"whisper-{MODELO_WHISPER}",
                "clasificacion": MODELO_LLM,
                "voz": MODELO_VOZ,
            },
            "motivo": decision.motivo,
            "respuesta": texto,
            "audio_respuesta": ruta_audio,
            "imagen_respuesta": foto,
            "error_voz": error_voz,
            "carta": registro_carta,
            "donde": registro_donde,
        },
        ruta_registro,
    )
    return Respuesta(oido, decision.eleccion, texto, ruta_audio, foto)
