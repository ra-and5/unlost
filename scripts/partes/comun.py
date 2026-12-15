"""Lo que comparten todos los cuadernos: crear celdas, instalar, subir los
ejemplos que falten, ver un ejemplo y el código de unlost/."""

import ast
import base64
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent

# Orden en que se usan las piezas. Cada una solo usa las de antes.
ORDEN = ["perfil", "registro", "voz", "clasificador", "cambio", "carta", "lectura_carta", "plato", "imagen", "donde", "owl", "vectores", "control", "asistente"]

# Lo que instalan todos. Las comillas evitan que la terminal lea «>=» como una redirección.
PAQUETES = ["openai-whisper", "gTTS", '"transformers>=4.57"', "torchvision"]

NOMBRES = {"lucia": "Lucía", "tom": "Tom"}


def celda_markdown(texto: str, id: str | None = None) -> dict:
    """Una celda de texto. Con id, los enlaces #scrollTo=<id> saltan a ella en Colab."""
    return {"cell_type": "markdown", "metadata": {"id": id} if id else {}, "source": texto.splitlines(keepends=True)}


def celda_codigo(codigo: str, titulo: str | None = None) -> dict:
    """Una celda de código. Con título va plegada: Colab enseña el título y el código se abre con un clic."""
    metadata = {}
    if titulo:
        codigo = f"#@title {titulo}\n" + codigo
        metadata["cellView"] = "form"
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": metadata,
        "outputs": [],
        "source": codigo.splitlines(keepends=True),
    }


def sin_titulo(codigo: str) -> str:
    """El código de una celda sin su línea #@title."""
    return codigo.split("\n", 1)[1] if codigo.startswith("#@title ") else codigo


def enlace(texto: str, destino: str) -> str:
    """Un enlace a la celda con ese id. Colab sigue #scrollTo=<id> dentro del cuaderno (las anclas <a id> no)."""
    return f"[{texto}](#scrollTo={destino})"


def imagen(ruta: Path, alt: str) -> str:
    """Una imagen dentro del markdown, en base64, como en el cuaderno de la asignatura.
    Colab pierde los adjuntos del markdown al abrir el cuaderno desde GitHub."""
    tipo = "jpeg" if ruta.suffix in (".jpg", ".jpeg") else "png"
    return f"![{alt}](data:image/{tipo};base64,{base64.b64encode(ruta.read_bytes()).decode()})"


REPO = "https://github.com/ra-and5/unlost"
COLAB = "https://colab.research.google.com/github/ra-and5/unlost/blob/main"


def enlace_evidencia(nombre: str) -> str:
    """El enlace a un cuaderno por partes ejecutado en Colab, en GitHub y en Colab."""
    return (f"[`evidencias/{nombre}.ipynb`]({REPO}/blob/main/evidencias/{nombre}.ipynb) · "
            f"[Abrir en Colab]({COLAB}/evidencias/{nombre}.ipynb)")


# La primera celda de código de los cuadernos que dibujan el plato. Pide el
# secreto nada más empezar: si el permiso sale a mitad, se agota el tiempo y
# SD 3.5 no se descarga.
COMPROBAR_TOKEN = """# Pide ya el permiso para leer el secreto HF_TOKEN (SD 3.5 Medium lo necesita), sin enseñarlo.
# Va antes del pip, así que no carga huggingface_hub: el pip lo actualiza después
# y la versión vieja, ya cargada, rompería transformers.
from google.colab import userdata

try:
    userdata.get("HF_TOKEN")
    print("Token de Hugging Face encontrado")
except Exception:
    print("Falta el secreto HF_TOKEN con acceso desde el cuaderno: el plato no se dibujará")
"""


def instalacion(paquetes: list[str]) -> str:
    return "!pip install -q " + " ".join(PAQUETES + [p for p in paquetes if p not in PAQUETES])


def subir_ejemplos(archivos: list[str]) -> str:
    """La celda que pide, carpeta por carpeta, los archivos de ejemplos/ que falten de este cuaderno.
    Cada archivo es «carpeta/nombre», y cada carpeta se sube entera, con Ctrl+A."""
    return f'''import os

NECESARIOS = {sorted(set(archivos))!r}


def faltan_en(lista):
    return [r for r in lista if not os.path.exists(os.path.join("ejemplos", r))]


carpetas = sorted({{r.split("/")[0] for r in faltan_en(NECESARIOS)}})
for carpeta in carpetas:
    from google.colab import files

    faltan = [r.split("/", 1)[1] for r in faltan_en(NECESARIOS) if r.startswith(carpeta + "/")]
    print(f"Faltan {{len(faltan)}} archivos de ejemplos/{{carpeta}}/: {{', '.join(faltan)}}")
    print(f"Sube todo lo de la carpeta ejemplos/{{carpeta}}/ del repositorio: entra en ella, Ctrl+A y Abrir.")
    subidos = files.upload()
    os.makedirs(os.path.join("ejemplos", carpeta), exist_ok=True)
    for nombre, datos in subidos.items():
        with open(os.path.join("ejemplos", carpeta, nombre), "wb") as archivo:
            archivo.write(datos)
        # files.upload también deja una copia en la carpeta actual, que sobra
        if os.path.exists(nombre):
            os.remove(nombre)

if carpetas:
    siguen = faltan_en(NECESARIOS)
    print(f"Siguen faltando: {{', '.join(siguen)}}" if siguen else "Ya están todos en ejemplos/")
'''


# Función de los ejemplos. Reproduce la pregunta, llama a atender (con la foto
# o el vídeo si el ejemplo lo tiene) y enseña una tarjeta: lo que oyó (con su
# WER si se sabe la frase), la seguridad de cada opción, lo que eligió con ✓ o ✗,
# la respuesta, que queda en salidas/, la foto marcada si la hay, las preguntas
# para el camarero de los platos grises y cuánto tardó
# cada paso. Con los colores esperados de una carta, los compara plato a plato,
# en orden, porque el modelo puede escribir el nombre un poco distinto. Con el
# sitio real de una foto de dónde estoy, enseña la foto y a cuántos km cae el
# punto más probable. Cada ejemplo se guarda para las medidas (WER, tiempos y
# matriz de confusión), y el registro entero se ve con ver_registro().
VER_EJEMPLO = '''import base64
import json
import os
import re
import unicodedata
from statistics import median

from IPython.display import HTML, Audio, Image, Markdown, Video, display

OPCIONES_MATRIZ = ["carta", "control", "donde", "ninguna"]
PASOS_TARJETA = {"oir": "oír", "entender": "entender", "hacer": "hacer", "hablar": "hablar"}
RESULTADOS = {}  # lo que dio cada ejemplo, para las medidas. Si se repite uno, se queda el último


def coma(numero, decimales=2):
    return f"{numero:.{decimales}f}".replace(".", ",")


def palabras(texto):
    # Para el WER se comparan palabras, sin mayúsculas, tildes ni signos,
    # como hace el normalizador de Whisper.
    sin_tildes = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]", " ", sin_tildes).split()


def errores_de_palabra(correcta, oida):
    # Distancia de edición por palabras: sustituidas + borradas + añadidas (S + D + I).
    a, b = palabras(correcta), palabras(oida)
    fila = list(range(len(b) + 1))
    for i, pa in enumerate(a, start=1):
        anterior, fila[0] = fila[0], i
        for j, pb in enumerate(b, start=1):
            anterior, fila[j] = fila[j], min(fila[j] + 1, fila[j - 1] + 1, anterior + (pa != pb))
    return fila[-1], len(a)


def barra(seguridad, ancho=20):
    return "█" * round(seguridad * ancho) + "·" * (ancho - round(seguridad * ancho))


def lado_a_lado(fotos):
    # Dos fotos en la misma fila, cada una con su pie, para comparar la bandeja de antes y la de después.
    figuras = []
    for ruta, pie in fotos:
        with open(ruta, "rb") as archivo:
            datos = base64.b64encode(archivo.read()).decode()
        figuras.append(f'<figure style="margin:0"><img src="data:image/jpeg;base64,{datos}" width="400">'
                       f'<figcaption>{pie}</figcaption></figure>')
    return '<div style="display:flex;gap:12px">' + "".join(figuras) + "</div>"


def pedir_a_unlost(audio, perfil, imagen=None):
    # Una petición a Unlost y la línea que deja en el registro.
    respuesta = atender(audio, PERFILES_DEMO[perfil], imagen=imagen)
    with open(RUTA_REGISTRO, encoding="utf-8") as archivo:
        return respuesta, json.loads(archivo.readlines()[-1])


def guardar_resultado(audio, imagen, perfil, frase, esperado, respuesta, ultima, **extra):
    # Lo que dio cada ejemplo, para las medidas de su parte. Devuelve el WER si se sabe la frase.
    wer = None
    if frase:
        errores, total = errores_de_palabra(frase, respuesta.oido)
        wer = errores / total
    RESULTADOS[(audio, imagen)] = {"audio": audio, "imagen": imagen, "perfil": perfil, "frase": frase,
                                   "oido": respuesta.oido, "wer": wer, "esperado": esperado,
                                   "eleccion": respuesta.eleccion, "texto": respuesta.texto,
                                   "tiempos": ultima.get("tiempos") or {}, "registro": ultima, **extra}
    return wer


def nombre_del_objeto(nombre):
    # «a car key fob» es la frase que se le da a OWLv2. En la tabla va su nombre en español.
    return globals().get("NOMBRES", {}).get(nombre, {}).get("es", nombre)


def ver_ejemplo(audio, perfil, esperado, imagen=None, colores=None, real=None, frase=None, bandeja_nueva=False,
                sitio=None, faltan=None):
    # bandeja_nueva: la foto de antes del escáner empieza otro control, así que se
    # borra la bandeja que quedara de una ejecución anterior.
    if bandeja_nueva:
        borrar_bandeja(CARPETA_SALIDAS)
    print("Pregunta")
    display(Audio(audio))
    if real and es_video(imagen):
        display(Video(imagen, embed=True, width=400))
    elif real:
        display(Image(filename=imagen, width=400))
    respuesta, ultima = pedir_a_unlost(audio, perfil, imagen)
    wer = guardar_resultado(audio, imagen, perfil, frase, esperado, respuesta, ultima,
                            colores=colores, real=real, sitio=sitio, faltan=faltan)
    if frase:
        print(f"Oye       «{respuesta.oido}»  (se dijo «{frase}», WER {coma(100 * wer, 0)} %)")
    else:
        print(f"Oye       «{respuesta.oido}»")
    seguridades = ultima.get("seguridades") or {}
    for opcion in sorted(seguridades, key=seguridades.get, reverse=True):
        print(f"          {opcion:<8} {barra(seguridades[opcion])} {coma(seguridades[opcion])}")
    # Dudar no es acertar, pero tampoco equivocarse: Unlost pregunta en vez de actuar.
    print(f"Elige     {respuesta.eleccion} {marca_de(respuesta.eleccion, esperado)}  (se esperaba {esperado})")
    print(f"Contesta  «{respuesta.texto}»")
    if respuesta.audio:
        display(Audio(respuesta.audio))
    control = ultima.get("control") or {}
    if respuesta.imagen_respuesta and control.get("momento") == "despues":
        # La marcada es la de antes, con lo que falta en rojo. Al lado, la de después, derecha.
        derecha = os.path.join(CARPETA_SALIDAS, "derecha_" + os.path.splitext(os.path.basename(imagen))[0] + ".jpg")
        display(HTML(lado_a_lado([(respuesta.imagen_respuesta, "Antes del escáner, marcada"),
                                  (derecha if os.path.exists(derecha) else imagen, "Al recogerla")])))
        filas = ["| Objeto | Parecido | Color |", "|---|---|---|"]
        for objeto in control.get("objetos") or []:
            parecido = "-" if objeto["parecido"] is None else coma(objeto["parecido"])
            filas.append(f"| {nombre_del_objeto(objeto['nombre'])} | {parecido} | {objeto['estado']} |")
        display(Markdown("\\n".join(filas)))
    elif respuesta.imagen_respuesta:
        display(Image(filename=respuesta.imagen_respuesta))
    # Los grises llevan solo «?» en la foto, y aquí la pregunta para el camarero.
    grises = [p for p in (ultima.get("carta") or {}).get("platos") or [] if p.get("preguntas")]
    if grises:
        print("Al camarero")
        for p in grises:
            print(f"  ? {p['nombre']}: {' / '.join(p['preguntas'])}")
    if colores:
        platos = (ultima.get("carta") or {}).get("platos") or []
        print(f"Colores ({len(platos)} platos leídos, {len(colores)} esperados)")
        for i, (nombre, color) in enumerate(colores):
            sale = platos[i] if i < len(platos) else None
            marca_color = "✓" if sale and sale["color"] == color else "✗"
            leido = f"{sale['nombre']}, {sale['color']}" if sale else "no leído"
            print(f"  {marca_color} {i + 1}. {nombre}: se esperaba {color}, sale {leido}")
    if real and ultima.get("donde"):
        punto = ultima["donde"]["puntos"][0]
        print(f"El punto más probable cae a {coma(distancia_km((punto['lat'], punto['lon']), real), 1)} km del sitio real")
    tiempos = ultima.get("tiempos") or {}
    if tiempos:
        print("Tarda     " + " · ".join(f"{PASOS_TARJETA[p]} {coma(s, 1)} s" for p, s in tiempos.items()))


def marca_de(eleccion, esperado):
    return "✓" if eleccion == esperado else ("↺ pregunta" if eleccion == "duda" else "✗")


def medir_base(ejemplos):
    # Los audios de la base sin tarjeta: una fila por audio, y cada uno cuenta en las medidas.
    # Cada ejemplo es (audio, perfil, lo que se esperaba, la frase dicha o None si es a ciegas).
    filas = ["| Audio | Oyó Whisper | Se esperaba | Eligió | La opción más segura |", "|---|---|---|---|---|"]
    for audio, perfil, esperado, frase in ejemplos:
        respuesta, ultima = pedir_a_unlost(audio, perfil)
        guardar_resultado(audio, None, perfil, frase, esperado, respuesta, ultima)
        seguridades = ultima.get("seguridades") or {}
        mejor = max(seguridades, key=seguridades.get) if seguridades else None
        segura = f"{mejor} {coma(seguridades[mejor])}" if mejor else "-"
        nombre = os.path.splitext(os.path.basename(audio))[0]
        filas.append(f"| {nombre} | {respuesta.oido} | {esperado} | {respuesta.eleccion} "
                     f"{marca_de(respuesta.eleccion, esperado)} | {segura} |")
    display(Markdown("\\n".join(filas)))


def de_la_carpeta(carpeta):
    return [r for (audio, _), r in RESULTADOS.items() if f"/{carpeta}/" in audio]


def ver_wer(carpeta):
    # WER total = errores de todas las frases entre palabras de todas las frases.
    filas = ["| Se dijo | Oyó Whisper | WER |", "|---|---|---|"]
    errores = total = 0
    for r in de_la_carpeta(carpeta):
        if r["frase"]:
            e, n = errores_de_palabra(r["frase"], r["oido"])
            errores, total = errores + e, total + n
            filas.append(f"| {r['frase']} | {r['oido']} | {coma(100 * e / n, 0)} % |")
    if total:
        filas.append(f"| **Total** ({total} palabras) | | **{coma(100 * errores / total, 1)} %** |")
    display(Markdown("\\n".join(filas)))


def ver_tiempos(carpeta):
    # La primera petición carga los modelos, así que va aparte de la mediana del resto.
    resultados = [r for r in de_la_carpeta(carpeta) if r["tiempos"]]
    if not resultados:
        return
    filas = ["| Paso | Primera vez (con la carga) | Mediana del resto |", "|---|---|---|"]
    for paso, nombre in PASOS_TARJETA.items():
        resto = [r["tiempos"][paso] for r in resultados[1:]]
        mediana = f"{coma(median(resto), 2)} s" if resto else "-"
        filas.append(f"| {nombre} | {coma(resultados[0]['tiempos'][paso], 2)} s | {mediana} |")
    display(Markdown("\\n".join(filas)))


def ver_matriz(carpeta):
    # Filas, lo que se esperaba. Columnas, lo que eligió. Lo que cae en la diagonal acierta.
    columnas = OPCIONES_MATRIZ + ["duda"]
    resultados = de_la_carpeta(carpeta)
    filas = ["| Se esperaba ↓ · Eligió → | " + " | ".join(columnas) + " |", "|---|" + "---|" * len(columnas)]
    for esperado in OPCIONES_MATRIZ:
        cuentas = [sum(1 for r in resultados if r["esperado"] == esperado and r["eleccion"] == c) for c in columnas]
        celdas = [f"**{n}**" if c == esperado and n else (str(n) if n else "·") for c, n in zip(columnas, cuentas)]
        filas.append(f"| {esperado} | " + " | ".join(celdas) + " |")
    aciertos = sum(1 for r in resultados if r["esperado"] == r["eleccion"])
    display(Markdown("\\n".join(filas) + f"\\n\\n**{aciertos} de {len(resultados)}** en la diagonal."))


QUIEN = {"lucia": "Lucía", "tom": "Tom"}
EMOJIS = {"verde": "🟢", "amarillo": "🟡", "rojo": "🔴", "gris": "⚪", None: "-"}


def tabla_matriz(pares, filas, columnas):
    # Matriz de confusión en markdown. pares son (esperado, sale). La diagonal, en negrita.
    lineas = ["| Se esperaba ↓ · Sale → | " + " | ".join(columnas) + " |", "|---|" + "---|" * len(columnas)]
    for esperado in filas:
        cuentas = [sum(1 for e, s in pares if e == esperado and s == c) for c in columnas]
        celdas = [f"**{n}**" if c == esperado and n else (str(n) if n else "·") for c, n in zip(columnas, cuentas)]
        lineas.append(f"| {esperado} | " + " | ".join(celdas) + " |")
    return "\\n".join(lineas)


def precision_recall(pares, clase):
    # Precision: de lo que sale como clase, cuánto lo era. Recall: de lo que era clase, cuánto sale.
    tp = sum(1 for e, s in pares if e == clase and s == clase)
    salen = sum(1 for _, s in pares if s == clase)
    eran = sum(1 for e, _ in pares if e == clase)
    return (tp / salen if salen else None), (tp / eran if eran else None)


def tabla_precision_recall(pares, clases):
    lineas = ["| Clase | Precision | Recall |", "|---|---|---|"]
    for clase in clases:
        p, r = precision_recall(pares, clase)
        lineas.append(f"| {clase} | {'-' if p is None else coma(p)} | {'-' if r is None else coma(r)} |")
    return "\\n".join(lineas)


def wer_total(resultados):
    # WER de todas las frases conocidas, cada audio una vez: errores entre palabras dichas.
    vistos, errores, total = set(), 0, 0
    for r in resultados:
        if r["frase"] and r["audio"] not in vistos:
            vistos.add(r["audio"])
            e, n = errores_de_palabra(r["frase"], r["oido"])
            errores, total = errores + e, total + n
    return errores, total, len(vistos)


def linea_wer(resultados):
    errores, total, frases = wer_total(resultados)
    return f"**WER de Whisper:** {coma(100 * errores / total, 1)} % ({errores} de {total} palabras mal oídas, en {frases} frases)"


def metricas_base(carpeta):
    # La base: WER, la matriz de los 15 audios (con la duda aparte) y precision/recall de cada opción.
    resultados = de_la_carpeta(carpeta)
    pares = [(r["esperado"], r["eleccion"]) for r in resultados]
    aciertos = sum(1 for e, s in pares if e == s)
    display(Markdown(linea_wer(resultados) + "\\n\\n"
                     + tabla_matriz(pares, OPCIONES_MATRIZ, OPCIONES_MATRIZ + ["duda"])
                     + f"\\n\\n**{aciertos} de {len(pares)}** en la diagonal.\\n\\n"
                     + tabla_precision_recall(pares, OPCIONES_MATRIZ)))


def metricas_carta(carpeta):
    # La carta: WER y, en la carta preparada, la matriz de colores y precision/recall del verde,
    # que es lo que el viajero pide. Las cartas reales no tienen colores esperados.
    resultados = de_la_carpeta(carpeta)
    pares = []
    for r in resultados:
        platos = (r["registro"].get("carta") or {}).get("platos") or []
        for i, (_, color) in enumerate(r.get("colores") or []):
            pares.append((color, platos[i]["color"] if i < len(platos) else "no leído"))
    colores = ["verde", "amarillo", "rojo", "gris"]
    display(Markdown(linea_wer(resultados) + f"\\n\\n**Colores de la carta preparada** ({len(pares)} platos)\\n\\n"
                     + tabla_matriz(pares, colores, colores + ["no leído"]) + "\\n\\n"
                     + tabla_precision_recall(pares, ["verde"])))


def metricas_control(carpeta):
    # El control: cada objeto de las fotos de después, el color esperado (rojo si falta) frente
    # al que sale, y precision/recall del rojo, lo que falta.
    pares = []
    for r in de_la_carpeta(carpeta):
        control = r["registro"].get("control") or {}
        if control.get("momento") != "despues":
            continue
        for objeto in control.get("objetos") or []:
            pares.append(("rojo" if objeto["nombre"] in (r.get("faltan") or []) else "verde", objeto["estado"]))
    display(Markdown(f"**Objetos de las fotos de después** ({len(pares)})\\n\\n"
                     + tabla_matriz(pares, ["verde", "rojo"], ["verde", "gris", "rojo"]) + "\\n\\n"
                     + tabla_precision_recall(pares, ["rojo"])))


def ver_distancias(carpeta):
    # ¿Dónde estoy?: a cuántos km del sitio real cae el punto más probable y si acierta
    # (a 25 km o menos, la misma distancia de la regla de la duda), duda o falla.
    filas = ["| Sitio | Quién | Unlost dice | Error | |", "|---|---|---|---|---|"]
    casos = {"acierta": 0, "duda": 0, "falla": 0}
    for r in de_la_carpeta(carpeta):
        if not r.get("real"):
            continue
        donde = r["registro"].get("donde")
        error, km = "-", None
        if donde and donde.get("puntos"):
            punto = donde["puntos"][0]
            km = distancia_km((punto["lat"], punto["lon"]), r["real"])
            error = f"{coma(km, 1)} km"
        if not donde or donde.get("duda"):
            caso = "duda"
        else:
            caso = "acierta" if km is not None and km <= 25 else "falla"
        casos[caso] += 1
        marca = {"acierta": "✓ acierta", "duda": "↺ duda", "falla": "✗ falla"}[caso]
        filas.append(f"| {r['sitio']} | {QUIEN[r['perfil']]} | {r['texto']} | {error} | {marca} |")
    resumen = " · ".join(f"**{n}** {caso}" for caso, n in casos.items())
    display(Markdown("\\n".join(filas) + f"\\n\\n{resumen}"))


def ver_registro():
    # La última línea de registro.jsonl entera, para ver todo lo que guarda Unlost de una petición.
    with open(RUTA_REGISTRO, encoding="utf-8") as archivo:
        print(json.dumps(json.loads(archivo.readlines()[-1]), ensure_ascii=False, indent=2))
'''


def llamada_ver_ejemplo(audio: str, perfil: str, esperado: str, imagen: str | None = None,
                        colores: list | None = None, real: list | None = None, frase: str | None = None,
                        bandeja_nueva: bool = False, sitio: str | None = None, faltan: list | None = None) -> str:
    """Código de la celda de un ejemplo. La imagen, los colores, el sitio real, la frase dicha, el nombre
    del sitio y lo que falta en la bandeja solo se pasan si el ejemplo los tiene."""
    con_imagen = f", imagen={imagen!r}" if imagen else ""
    con_colores = f", colores={[tuple(c) for c in colores]!r}" if colores else ""
    con_real = f", real={tuple(real)!r}" if real else ""
    con_frase = f", frase={frase!r}" if frase else ""
    con_bandeja = ", bandeja_nueva=True" if bandeja_nueva else ""
    con_sitio = f", sitio={sitio!r}" if sitio else ""
    con_faltan = f", faltan={list(faltan)!r}" if faltan else ""
    return (f"ver_ejemplo({audio!r}, {perfil!r}, esperado={esperado!r}{con_imagen}{con_colores}{con_real}{con_frase}"
            f"{con_bandeja}{con_sitio}{con_faltan})")


def nombre_en_ejemplos(ruta: str) -> str:
    """«ejemplos/3-donde/foto.jpg» pasa a «3-donde/foto.jpg», la ruta dentro de ejemplos/."""
    return ruta.removeprefix("ejemplos/")


def sin_imports_internos(codigo: str) -> str:
    # En el notebook todo vive en el mismo espacio de nombres, así que los
    # imports entre archivos de unlost sobran. Por eso se escriben en una línea.
    lineas = codigo.splitlines(keepends=True)
    return "".join(l for l in lineas if not l.startswith("from unlost."))


def celdas_del_codigo(raiz: Path = RAIZ, entrega: bool = False) -> list[dict]:
    """Una celda plegada por archivo de unlost/, en orden. En los cuadernos por partes cada una
    lleva encima su título y su docstring. En la entrega, solo una línea para todas, como el
    cuaderno de la asignatura. Todos los cuadernos llevan todo el código, porque asistente.py
    necesita los nombres de todas las piezas al definirse y los modelos solo se cargan al usarlos."""
    if entrega:
        celdas = [celda_markdown(
            "## 5. Código fuente\n\n"
            f"Los {len(ORDEN)} archivos de `unlost/`, en el orden del pipeline. Cada celda se despliega para ver su código.", id="codigo")]
    else:
        celdas = [celda_markdown(
            "## El código\n\n"
            "Cada archivo de `unlost/`, en el orden en que se usan, plegado (se abre con un clic). Definirlo todo "
            "tarda segundos, porque los modelos se cargan la primera vez que hacen falta.", id="codigo"
        )]
    for numero, nombre in enumerate(ORDEN, start=1):
        codigo = (raiz / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        if not entrega:
            descripcion = ast.get_docstring(ast.parse(codigo)) or ""
            celdas.append(celda_markdown(f"### {numero}. `{nombre}.py`\n\n{descripcion}"))
        celdas.append(celda_codigo(sin_imports_internos(codigo), titulo=f"unlost/{nombre}.py"))
    return celdas
