"""El asistente. Oye al viajero, decide qué pide, le contesta en voz alta y deja
registro de todo."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import perf_counter

from unlost.cambio import cambio, importe, pedir_a_la_web, precio_convertido
from unlost.carta import FRASES, GRIS, pintar, preguntas_camarero, recomendacion, tipicos_con_qwen, tipicos_de, verdes_en_orden
from unlost.clasificador import MODELO_LLM, decidir, mensaje, puntuar_opciones
from unlost.control import FRASES_CONTROL, NOMBRES, UMBRAL_ESTA, UMBRAL_FALTA, borrar_bandeja, de_mas, emparejar, enderezar, estados, frase_antes, frase_despues, guardar_bandeja, leer_bandeja, objetos_de_la_foto
from unlost.donde import FRASES_DONDE, MODELO_GEO, duda, duda_video, es_video, frase_del_sitio, nombre_del_punto, pedir_nombre, pintar_mapa, puntos_geoclip, sacar_fotogramas
from unlost.imagen import Marca, marcar
from unlost.lectura_carta import MODELO_CARTA, leer_con_qwen_vl, platos_de_la_respuesta
from unlost.perfil import Perfil
from unlost.plato import FRASES_PLATO, MODELO_PLATO, borrar_pendiente, dibujar_con_sd35, frase_del_plato, guardar_pendiente, leer_pendiente, numero_del_plato, numero_dicho, plato_con_numero, rotular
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
    leer: object = leer_con_qwen_vl
    tipicos: object = tipicos_con_qwen
    pedir_cambio: object = pedir_a_la_web


def ver_carta(audio: str, imagen: str, perfil: Perfil, modelos: ModelosCarta, carpeta_salidas: str) -> tuple[str, str | None, dict]:
    """La carta sin sustos. Devuelve lo que dice Unlost, la ruta de la foto
    marcada y lo que va al registro."""
    from PIL import Image

    frases = FRASES[perfil.idioma]
    registro = {"modelo_carta": MODELO_CARTA}
    try:
        respuesta, registro["tiempos"] = modelos.leer(imagen)
        with Image.open(imagen) as foto:
            ancho, alto = foto.size
    except Exception as error:
        registro["foto_no_vale"] = f"el modelo falló, {type(error).__name__}: {error}"
        return frases["no_vale"], None, registro

    lectura = platos_de_la_respuesta(respuesta, perfil, ancho, alto)
    registro["respuesta_cortada"] = lectura.cortada
    if lectura.no_vale:
        registro.update(foto_no_vale=lectura.no_vale, respuesta_modelo=respuesta[:500])
        return frases["no_vale"], None, registro

    moneda = lectura.moneda
    cambio_ = cambio(moneda, perfil.moneda, modelos.pedir_cambio) if moneda else None
    pintar(lectura.platos, perfil, cambio_)

    # Cada verde lleva el número con el que lo dice la voz, para poder pedir verlo.
    de_aqui = tipicos_de(lectura.platos, modelos.tipicos, lectura.idioma)
    ordenados = verdes_en_orden(lectura.platos, de_aqui)

    marcas, registro_platos = [], []
    for plato, detalle in zip(lectura.platos, lectura.detalles):
        precio = ""
        if plato.precio is not None:
            precio = precio_convertido(plato.precio, moneda, cambio_, perfil.idioma) if moneda else importe(plato.precio, "", perfil.idioma).strip()
        preguntas = preguntas_camarero(plato, perfil, lectura.idioma or "") if plato.color == GRIS else []
        rotulo = precio
        # En la foto el gris lleva solo «?»: con la pregunta entera los rótulos se
        # amontonaban. La pregunta para el camarero queda en el registro.
        if plato.color == GRIS:
            rotulo = "?"
        numero = None
        for i in range(len(ordenados)):
            if ordenados[i] is plato:
                numero = i + 1
        if numero is not None:
            rotulo = f"{numero} · {precio}" if precio else str(numero)
        if plato.caja:
            marcas.append(Marca(plato.caja, plato.color, rotulo))
        registro_platos.append({"nombre": plato.nombre, "numero": numero, "precio": precio or None, "color": plato.color,
                                "motivo": plato.motivo, "citas": plato.citas, "preguntas": preguntas, **detalle})

    texto = recomendacion(lectura.platos, perfil, cambio_, moneda, modelos.tipicos, lectura.idioma, de_aqui, numerar=True)
    if moneda is None and any(p.precio is not None for p in lectura.platos):
        texto += frases["sin_moneda"]
    # La pregunta pendiente: los verdes se guardan hasta la petición siguiente.
    # Va antes del camarero, porque la respuesta de la carta termina siempre con él.
    pendientes = []
    for registrado in registro_platos:
        if registrado["numero"] is not None:
            pendientes.append({"numero": registrado["numero"], "nombre": registrado["nombre"],
                               "descripcion": registrado["descripcion"] or ""})
    if pendientes:
        pendientes.sort(key=numero_del_plato)
        guardar_pendiente(pendientes, carpeta_salidas)
        texto += " " + FRASES_PLATO[perfil.idioma]["pregunta"]
    else:
        borrar_pendiente(carpeta_salidas)
    texto += " " + frases["camarero"]
    registro.update(
        idioma_carta=lectura.idioma,
        moneda_carta=moneda,
        cambio={"origen": cambio_.origen, "fecha": cambio_.fecha, "tipo": cambio_.tipo} if cambio_ else None,
        platos=registro_platos,
        foto_no_vale=None,
    )
    return texto, marcar(imagen, marcas, ruta_salida(audio, "jpg", carpeta_salidas, imagen)), registro

@dataclass
class ModelosPlato:
    """El modelo que dibuja el plato. Por defecto SD 3.5 Medium, y en los tests uno de mentira."""
    dibujar: object = dibujar_con_sd35


def ver_plato(audio: str, numero: int, pendientes: list[dict], perfil: Perfil, modelos: ModelosPlato,
              carpeta_salidas: str) -> tuple[str, str | None, dict]:
    """Dibuja el plato verde con ese número de la última carta. Devuelve lo que
    dice Unlost, la ruta de la imagen y lo que va al registro. La voz solo dice
    el nombre del plato, que es de la carta, y que la imagen es orientativa."""
    frases = FRASES_PLATO[perfil.idioma]
    registro = {"numero": numero, "modelo": MODELO_PLATO, "nombre": None, "frase": None,
                "tiempos": None, "imagen": None, "error": None}
    plato = plato_con_numero(pendientes, numero)
    if plato is None:
        registro["error"] = "no hay ningún plato verde con ese número"
        return frases["no_esta"].format(numero=numero, maximo=len(pendientes)), None, registro

    frase = frase_del_plato(plato["nombre"], plato["descripcion"])
    registro["nombre"] = plato["nombre"]
    registro["frase"] = frase
    try:
        imagen, registro["tiempos"] = modelos.dibujar(frase)
    except Exception as error:
        registro["error"] = f"{type(error).__name__}: {error}"
        return frases["fallo"], None, registro

    imagen = rotular(imagen, frases["rotulo"])
    Path(carpeta_salidas).mkdir(parents=True, exist_ok=True)
    ruta = str(Path(carpeta_salidas) / f"{Path(audio).stem}_plato_{numero}.png")
    imagen.save(ruta)
    registro["imagen"] = ruta
    return frases["dibujado"].format(nombre=plato["nombre"]), ruta, registro


@dataclass
class ModelosDonde:
    """GeoCLIP, Nominatim, el mapa y los fotogramas del vídeo. Por defecto los de verdad, y en los tests unos de mentira."""
    puntos: object = puntos_geoclip
    pedir_nombre: object = pedir_nombre
    pintar: object = pintar_mapa
    fotogramas: object = sacar_fotogramas


def ver_donde(audio: str, imagen: str, perfil: Perfil, modelos: ModelosDonde, carpeta_salidas: str) -> tuple[str, str | None, dict]:
    """¿Dónde estoy? Devuelve lo que dice Unlost, la ruta del mapa y lo que va al registro.
    Con un vídeo, GeoCLIP mira cada fotograma y el centro va primero en los puntos."""
    video = None
    foto = imagen
    if es_video(imagen):
        fotos = modelos.fotogramas(imagen, str(Path(carpeta_salidas) / f"fotogramas_{Path(imagen).stem}"))
        video = {"fotogramas": fotos, "coinciden": None}
        if not fotos:
            return FRASES_DONDE[perfil.idioma]["sin_video"], None, {
                "modelo": MODELO_GEO, "video": video, "motivo": "no se pudo sacar ningún fotograma del vídeo"}
        foto = fotos[0]  # con un solo fotograma, se lee como una foto
    if video and len(video["fotogramas"]) > 1:
        por_fotograma = [modelos.puntos(f)[0] for f in video["fotogramas"]]
        dudo, centro, video["coinciden"], lejos, motivo = duda_video(por_fotograma)
        puntos = [por_fotograma[centro]] + [p for i, p in enumerate(por_fotograma) if i != centro]
        video["centro"] = video["fotogramas"][centro]
    else:
        puntos = modelos.puntos(foto)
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
        "video": video,
    }
    return texto, mapa, registro


@dataclass
class ModelosControl:
    """OWLv2, CLIP y DINOv2 juntos. Por defecto los de verdad, y en los tests unos de mentira."""
    objetos: object = objetos_de_la_foto


def ver_bandeja(audio: str, imagen: str, perfil: Perfil, modelos: ModelosControl, carpeta_salidas: str) -> tuple[str, str | None, dict]:
    """El control de seguridad. Si no hay bandeja guardada, la foto es la de
    antes del escáner: se guarda. Si la hay, es la de después: se compara y se
    borra. Devuelve lo que dice Unlost, la foto marcada y lo que va al registro."""
    frases = FRASES_CONTROL[perfil.idioma]
    Path(carpeta_salidas).mkdir(parents=True, exist_ok=True)
    derecha = enderezar(imagen, str(Path(carpeta_salidas) / f"derecha_{Path(imagen).stem}.jpg"))
    objetos = modelos.objetos(derecha)
    guardada = leer_bandeja(carpeta_salidas)
    registro = {
        "momento": "antes" if guardada is None else "despues",
        "objetos": [],
        "de_mas": [],
        "umbrales": {"esta": UMBRAL_ESTA, "falta": UMBRAL_FALTA},
        "foto_no_vale": len(objetos) == 0,
    }
    # Sin objetos no se guarda ni se borra nada, para que pueda mirar otra vez.
    if len(objetos) == 0:
        return frases["nada"], None, registro

    salida = ruta_salida(audio, "jpg", carpeta_salidas, imagen)
    marcas = []
    if guardada is None:
        guardar_bandeja(derecha, objetos, carpeta_salidas)
        nombres = []
        for objeto in objetos:
            nombres.append(objeto.nombre)
            # Aún no se sabe si volverá, así que va en amarillo.
            marcas.append(Marca(objeto.caja, "amarillo", NOMBRES[objeto.nombre][perfil.idioma]))
            registro["objetos"].append({"nombre": objeto.nombre, "caja": list(objeto.caja), "parecido": None, "estado": None})
        texto = frase_antes(nombres, perfil.idioma)
        foto = marcar(derecha, marcas, salida)
        return texto, foto, registro

    # Después: la foto que se marca es la de antes, que tiene todos los objetos
    # y así se ve en rojo lo que falta (decisión 9).
    foto_antes, antes = guardada
    parecidos = emparejar(antes, objetos)
    colores = estados(antes, parecidos)
    nombres = []
    for i in range(len(antes)):
        nombres.append(antes[i].nombre)
        marcas.append(Marca(antes[i].caja, colores[i], NOMBRES[antes[i].nombre][perfil.idioma]))
        registro["objetos"].append({"nombre": antes[i].nombre, "caja": list(antes[i].caja), "parecido": parecidos[i], "estado": colores[i]})
    nuevos = []
    for objeto in de_mas(antes, objetos):
        nuevos.append(objeto.nombre)
    registro["de_mas"] = nuevos
    texto = frase_despues(nombres, colores, nuevos, perfil.idioma)
    foto = marcar(foto_antes, marcas, salida)
    borrar_bandeja(carpeta_salidas)
    return texto, foto, registro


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
    modelos_control: ModelosControl | None = None,
    modelos_plato: ModelosPlato | None = None,
) -> Respuesta:
    # imagen es la ruta de lo que ven las gafas, una foto o un vídeo. Cada
    # funcionalidad decide cómo leerla.
    # Los modelos llegan como argumentos para que los tests puedan pasar unos
    # de mentira. Por defecto son los de verdad.
    # Cuánto tarda cada paso, en segundos, para saber cuánto espera el viajero
    # y dónde se va el tiempo. La primera vez incluye cargar el modelo.
    tiempos = {}
    inicio = perf_counter()
    oido = transcribir(audio, perfil.idioma)
    tiempos["oir"] = perf_counter() - inicio
    inicio = perf_counter()
    seguridades = puntuar(oido)
    decision = decidir(seguridades)
    tiempos["entender"] = perf_counter() - inicio
    inicio = perf_counter()
    eleccion = decision.eleccion
    motivo = decision.motivo
    foto, registro_carta, registro_donde, registro_control, registro_plato = None, None, None, None, None

    # ¿Contesta a la pregunta de la carta anterior? Solo si hay pregunta
    # pendiente, dice un número y no pide otra cosa: el control, ¿dónde estoy?
    # o una carta nueva con su foto.
    pendientes = leer_pendiente(carpeta_salidas)
    numero = numero_dicho(oido)
    pide_otra_cosa = eleccion in ("control", "donde") or (eleccion == "carta" and imagen is not None)
    if pendientes is not None and numero is not None and not pide_otra_cosa:
        eleccion = "carta"
        motivo = f"el viajero pidió ver el plato {numero} de la carta anterior"
        texto, foto, registro_plato = ver_plato(audio, numero, pendientes, perfil, modelos_plato or ModelosPlato(), carpeta_salidas)
    elif decision.eleccion == "carta":
        if imagen is None:
            texto = FRASES[perfil.idioma]["sin_foto"]
        else:
            borrar_pendiente(carpeta_salidas)
            texto, foto, registro_carta = ver_carta(audio, imagen, perfil, modelos_carta or ModelosCarta(), carpeta_salidas)
    elif decision.eleccion == "donde":
        if imagen is None:
            texto = FRASES_DONDE[perfil.idioma]["sin_foto"]
        else:
            texto, foto, registro_donde = ver_donde(audio, imagen, perfil, modelos_donde or ModelosDonde(), carpeta_salidas)
    elif decision.eleccion == "control":
        if imagen is None:
            texto = FRASES_CONTROL[perfil.idioma]["sin_foto"]
        else:
            texto, foto, registro_control = ver_bandeja(audio, imagen, perfil, modelos_control or ModelosControl(), carpeta_salidas)
    else:
        texto = mensaje(decision, perfil.idioma)
    # Cualquier otra petición deja la pregunta de la carta sin contestar.
    if registro_plato is None and registro_carta is None:
        borrar_pendiente(carpeta_salidas)
    # gTTS necesita internet. Si falla, Unlost devuelve el texto igualmente y
    # apunta por qué no hubo voz, en vez de perder la respuesta entera.
    tiempos["hacer"] = perf_counter() - inicio
    error_voz = None
    inicio = perf_counter()
    try:
        ruta_audio = hablar(texto, perfil.idioma, ruta_salida(audio, "mp3", carpeta_salidas, imagen))
    except Exception as error:
        ruta_audio = None
        error_voz = f"{type(error).__name__}: {error}"
    tiempos["hablar"] = perf_counter() - inicio

    registrar(
        {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "audio": audio,
            "imagen": imagen,
            "oido": oido,
            "idioma": perfil.idioma,
            "eleccion": eleccion,
            "seguridades": {o: round(s, 3) for o, s in seguridades.items()},
            "modelos": {
                "transcripcion": f"whisper-{MODELO_WHISPER}",
                "clasificacion": MODELO_LLM,
                "voz": MODELO_VOZ,
            },
            "motivo": motivo,
            "respuesta": texto,
            "audio_respuesta": ruta_audio,
            "imagen_respuesta": foto,
            "error_voz": error_voz,
            "tiempos": {paso: round(segundos, 2) for paso, segundos in tiempos.items()},
            "carta": registro_carta,
            "donde": registro_donde,
            "control": registro_control,
            "plato": registro_plato,
        },
        ruta_registro,
    )
    return Respuesta(oido, eleccion, texto, ruta_audio, foto)
