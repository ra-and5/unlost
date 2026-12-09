"""Junta los archivos de unlost/ en el notebook que se entrega.

Uso: python scripts/exportar_notebook.py [ruta_de_salida]

Un .ipynb es un JSON, así que se escribe con la biblioteca estándar. El
notebook que sale no se edita a mano: se cambia el código y se vuelve a
generar.
"""

import ast
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "entrega" / "unlost.ipynb"
# La comparación de modelos de la 6.2 va en un cuaderno aparte, que no se entrega.
SALIDA_COMPARACION = RAIZ / "cuadernos" / "comparar_modelos.ipynb"

# Orden en que se usan las piezas. Cada una solo usa las de antes.
ORDEN = ["perfil", "registro", "voz", "clasificador", "cambio", "carta", "frases_carta", "lectura_carta", "imagen", "donde", "owl", "vectores", "control", "asistente"]

INSTALACION = "!pip install -q openai-whisper gTTS easyocr geoclip==1.3.0 staticmap==0.5.7"

EJEMPLOS = Path("ejemplos") / "ejemplos.json"
LIBRES = Path("ejemplos") / "libres.json"  # sin frase, el audio va sin la carpeta delante
CARTA = Path("ejemplos") / "carta.json"
DONDE = Path("ejemplos") / "donde.json"
CONTROL = Path("ejemplos") / "control.json"

# Si en Colab no está la carpeta ejemplos/, se piden los audios y las fotos y se guardan ahí.
SUBIR_EJEMPLOS = '''import os

if not os.path.isdir("ejemplos"):
    from google.colab import files

    print("No encuentro la carpeta ejemplos/. Sube los audios y las fotos de la demo, todos los .wav, .jpg y .png de ejemplos/ del repositorio.")
    subidos = files.upload()
    os.makedirs("ejemplos", exist_ok=True)
    for nombre, datos in subidos.items():
        with open(os.path.join("ejemplos", nombre), "wb") as archivo:
            archivo.write(datos)
        # files.upload también deja una copia en la carpeta actual, que sobra
        if os.path.exists(nombre):
            os.remove(nombre)
    print(f"Guardados {len(subidos)} archivos en ejemplos/")
'''

# Función de la demo. Reproduce la pregunta, llama a atender (con la foto o el
# vídeo si el ejemplo lo tiene), enseña lo que decidió, reproduce la respuesta,
# que queda en salidas/, enseña la foto marcada si la hay y debajo su línea de
# registro.jsonl. Con los colores esperados de una carta, los compara plato a
# plato, en orden, porque el OCR puede leer mal alguna letra del nombre. Con el
# sitio real de una foto de dónde estoy, enseña la foto y a cuántos km cae el
# punto más probable.
VER_EJEMPLO = '''import json
from IPython.display import Audio, Image, display


def ver_ejemplo(audio, perfil, esperado, imagen=None, colores=None, real=None):
    print("Pregunta")
    display(Audio(audio))
    if real:
        display(Image(filename=imagen, width=400))
    respuesta = atender(audio, PERFILES_DEMO[perfil], imagen=imagen)
    print(f"Oído: {respuesta.oido}")
    print(f"Elección: {respuesta.eleccion} (se esperaba {esperado})")
    print(f"Respuesta: {respuesta.texto}")
    if respuesta.audio:
        display(Audio(respuesta.audio))
    if respuesta.imagen_respuesta:
        display(Image(filename=respuesta.imagen_respuesta))
    with open(RUTA_REGISTRO, encoding="utf-8") as archivo:
        ultima = json.loads(archivo.readlines()[-1])
    if colores:
        platos = (ultima.get("carta") or {}).get("platos") or []
        print(f"Colores ({len(platos)} platos leídos, {len(colores)} esperados)")
        for i, (nombre, color) in enumerate(colores):
            sale = platos[i] if i < len(platos) else None
            marca = "✓" if sale and sale["color"] == color else "✗"
            leido = f"{sale['nombre']}, {sale['color']}" if sale else "no leído"
            print(f"  {marca} {i + 1}. {nombre}: se esperaba {color}, sale {leido}")
    if real and ultima.get("donde"):
        punto = ultima["donde"]["puntos"][0]
        print(f"El punto más probable cae a {distancia_km((punto['lat'], punto['lon']), real):.1f} km del sitio real")
    print("Registro")
    print(json.dumps(ultima, ensure_ascii=False, indent=2))
'''

# Lo que respondió Qwen2.5-1.5B-Instruct con la carta preparada el 07/12, con el
# OCR de verdad y sin muestreo, como en Colab. Es por lo que la base lee las
# frases claras con una tabla (cambio f1-frases-carta).
INTENTO_QWEN = """#### Primero lo intentamos con Qwen 1.5B

Antes de la tabla de frases, la carta la leía Qwen2.5-1.5B-Instruct, el LLM de la base, y el código solo aceptaba lo que citara tal cual. El 07/12 pasamos la carta preparada con lo que leyó EasyOCR de verdad, sin muestreo, de tres formas. Las tres fallaron.

**1. Toda la carta de golpe** (la extracción de `f1-carta`). De 7 platos devolvió 3, y para el carciofi citó «contiene frutta a guscio» como motivo de que no es vegetariano. La cita estaba en la carta, en la nota del pie, así que pasaba la comprobación. A Lucía solo le salió bien el cacio e pepe, y a Tom todo gris.

```
{"idioma": "it", "platos": [
  {"gluten": {"dice": "no apto", "cita": "contiene glutine"}, "vegetariana": {"dice": "no apto", "cita": "contiene frutta a guscio"}},
  {"gluten": {"dice": "apto", "cita": "senza glutine"}, "vegetariana": {"dice": "apto", "cita": "vegetariano"}},
  {"gluten": {"dice": "no apto", "cita": "contiene glutine"}, "vegetariana": {"dice": "no apto", "cita": "non è vegetale"}}]}
```

**2. Plato a plato**, con las notas de la carta. Encontró la frase buena, pero le puso «no dice».

| Plato | Gluten | Vegetariana |
|---|---|---|
| 1. Carciofi | «no dice», cita «Senza glutine» | «no dice», cita «vegetariano» |
| 4. Amatriciana | «contiene glutine» (no es una respuesta válida), cita «Trattoria Unlost» | «no dice», cita «Nessun piatto contiene frutta a guscio» |
| 6. Abbacchio | «no dice», cita «Senza glutine» | «no dice», cita «Carne d'agnello» |

**3. Puntuando sí, no o nada**, como el clasificador, sin generar texto. Salió casi al azar.

| Plato y pregunta | Respuesta de Qwen |
|---|---|
| Carciofi («senza glutine»), ¿lleva gluten? | sí, 0,68 |
| Amatriciana («contiene glutine»), ¿lleva gluten? | no, 0,80 |
| Tiramisù («frutta a guscio»), ¿lleva frutos secos? | no, 0,97 |

**Lo que aprendimos.** Un modelo de 1,5B encuentra la frase, pero no sabe qué significa. Las frases que importan para la salud son pocas y fijas en cada idioma, así que las lee el código con una tabla, como la leyenda de los números. Qwen solo completa lo que la tabla no aclara, y su cita tiene que estar en la carta y nombrar la restricción."""

TABLA_DE_FRASES = """#### Con la tabla de frases

El código lee «senza glutine», «contiene glutine», «vegetariano», «carne», «pistacchio» y parecidas en seis idiomas, y las notas para todos los platos («Nessun piatto contiene frutta a guscio, tranne il n. 7»). Debajo de cada ejemplo se compara plato a plato el color que sale con el esperado."""

# La comparación de modelos de la 6.2. Pasa la carta preparada por varios Qwen
# solo con el LLM, sin la tabla de frases, para medir lo que aporta cada uno.
# Es solo una comparación: la base sigue leyendo con la tabla.
INSTALAR_4_BITS = "!pip install -q bitsandbytes"

COMPARAR_MODELOS = '''import gc
import json
import time

MODELOS_A_COMPARAR = [
    ("Qwen2.5-1.5B", "Qwen/Qwen2.5-1.5B-Instruct", False),
    ("Qwen2.5-3B", "Qwen/Qwen2.5-3B-Instruct", False),
    ("Qwen2.5-7B en 4 bits", "Qwen/Qwen2.5-7B-Instruct", True),
]


def cargar_modelo(nombre, en_4_bits):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    if en_4_bits:
        ajustes = {"quantization_config": BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)}
    else:
        ajustes = {"torch_dtype": "auto"}
    return AutoTokenizer.from_pretrained(nombre), AutoModelForCausalLM.from_pretrained(nombre, device_map="auto", **ajustes)


def liberar_llm():
    # Quita el modelo cargado de la GPU antes del siguiente. Con None, la
    # próxima petición vuelve a cargar el de la base.
    globals()["_llm"] = None
    gc.collect()
    try:
        import torch

        torch.cuda.empty_cache()
    except ImportError:
        pass


def extraer_con_qwen(textos, buscadas, notas):
    # La lectura con Qwen que se midió en la 6.2, antes de que la base pasara a leer
    # solo con la tabla de frases. Solo vive en este cuaderno.
    claves = ", ".join(f'"{r}"' for r in buscadas)
    return preguntar_al_llm(
        "Te doy los platos de una carta, numerados desde 0, y sus notas generales. Para cada plato y "
        f"cada una de estas claves, {claves}, di lo que dice LA CARTA: \\"apto\\", \\"no apto\\" o "
        "\\"no dice\\". No uses lo que sepas del plato. En \\"cita\\" copia las palabras de la carta. "
        'Responde solo con JSON, por ejemplo {"platos": [{"gluten": {"dice": "apto", "cita": "senza glutine"}}]}.',
        "\\n".join(f"{i}: {t}" for i, t in enumerate(textos)) + "\\nNotas generales:\\n" + "\\n".join(notas),
        maximo_tokens=200 + 60 * len(textos) * len(buscadas),
    )


def leer_con_el_llm(platos, notas, perfil):
    # Solo cuenta lo que Qwen cita tal cual del plato o de una nota.
    buscadas = restricciones(perfil)
    try:
        por_plato = extraer_con_qwen([p.texto for p in platos], buscadas, notas)["platos"]
    except Exception:
        por_plato = []
    for i, plato in enumerate(platos):
        dato = por_plato[i] if i < len(por_plato) and isinstance(por_plato[i], dict) else {}
        for r in buscadas:
            d = dato.get(r) if isinstance(dato.get(r), dict) else {}
            cita = d.get("cita") or ""
            citada = cita and any(cita.lower() in t.lower() for t in [plato.texto] + notas)
            plato.dice[r] = d.get("dice") if d.get("dice") in (APTO, NO_APTO) and citada else NO_DICE


def colores_solo_con_el_llm(lineas, perfil):
    # Como ver_carta, pero sin la tabla de frases, las notas ni la leyenda.
    de_los_platos = [l for l in en_renglones(lineas) if not es_de_la_leyenda(l.texto)]
    platos, _ = agrupar_platos(de_los_platos)
    leer_con_el_llm(platos, notas_generales(de_los_platos, platos), perfil)
    moneda = moneda_de_la_carta(de_los_platos)
    pintar(platos, perfil, cambio(moneda, perfil.moneda, pedir_a_la_web) if moneda else None)
    return [p.color for p in platos]


def comparar_modelos(imagen="ejemplos/carta_preparada.png", modelos=MODELOS_A_COMPARAR, cargar=cargar_modelo):
    with open("ejemplos/carta.json", encoding="utf-8") as archivo:
        ejemplos = json.load(archivo)["como_funciona"]
    lineas = leer_texto(imagen)
    filas = []
    for etiqueta, nombre, en_4_bits in modelos:
        liberar_llm()
        inicio = time.time()
        globals()["_llm"] = cargar(nombre, en_4_bits)  # preguntar_al_llm usa el que esté cargado
        carga = time.time() - inicio
        aciertos = []
        for ejemplo in ejemplos:
            colores = colores_solo_con_el_llm(lineas, PERFILES_DEMO[ejemplo["perfil"]])
            aciertos.append(sum(1 for i, (_, color) in enumerate(ejemplo["esperado"])
                                if i < len(colores) and colores[i] == color))
        filas.append((etiqueta, aciertos, carga))
    liberar_llm()
    quienes = [ejemplo["perfil"] for ejemplo in ejemplos]
    print("| Modelo | " + " | ".join(f"{q}, aciertos de 7" for q in quienes) + " | Carga (s) |")
    print("|---|" + "---|" * len(quienes) + "---|")
    for etiqueta, aciertos, carga in filas:
        print(f"| {etiqueta} | " + " | ".join(str(a) for a in aciertos) + f" | {carga:.0f} |")
    return filas
'''

# Límites conocidos del clasificador, que vienen del cambio común en main y no
# se tocan en la rama de la carta.
LIMITE_CLASIFICADOR_DEMO = (
    "**Límite conocido del clasificador.** El criterio 6, «Mira mi maleta», sale cinta con seguridad 1,00 "
    "en vez de duda entre la cinta y el control. Un LLM pequeño puede equivocarse con mucha seguridad, y el "
    "umbral solo frena los errores con poca. No ajustamos la pregunta al caso que se evalúa. Se arreglaría "
    "mirando la foto (la cinta o la bandeja), y queda apuntado en el registro con sus números."
)
LIMITE_CLASIFICADOR_CIEGAS = (
    "**Límite conocido del clasificador.** En Colab el 08/12, con carta, cinta, control y donde, la prueba "
    "a ciegas bajó de 3 de 5 a 1 de 5. libre_2 («Me están choriendo») sale carta en vez de ninguna. libre_3, "
    "libre_4 («¿Eres del Barça o del Madrid?») y libre_5 salen duda, y libre_5 esperaba carta. Con cuatro "
    "opciones el modelo de 1,5B duda más. Cuando duda, Unlost pregunta y no hace nada por su cuenta, que "
    "es el fallo seguro. No retocamos los ejemplos de la pregunta para que salga la prueba."
)
# Lo que dio la celda de comparación en Colab (T4) el 07/12.
RESULTADO_COMPARACION = """**Resultado en Colab (T4), 07/12.**

| Modelo | Lucía, aciertos de 7 | Tom, aciertos de 7 | Carga (s) |
|---|---|---|---|
| Qwen2.5-1.5B | 1 | 0 | 7 |
| Qwen2.5-3B | 3 | 0 | 108 |
| Qwen2.5-7B en 4 bits | 2 | 0 | 406 |

**Por qué Tom saca 0.** Lo único que dice que los platos del 1 al 6 no llevan frutos secos es la nota del pie, «Nessun piatto contiene frutta a guscio, tranne il n. 7», y en esa ejecución no se le pasaba a Qwen. Ahora se le pasa, pero en la CPU Qwen 1.5B sigue dando 0 de 7. Responde con los nombres de los platos como claves («carciofi», «tonnarelli») en vez de «frutos secos», y todo se queda en «no dice». Al volver a ejecutar la comparación, los números de Tom con 3B y 7B pueden cambiar.

**Conclusión.** Un modelo mayor no arregla la lectura. El de 7B tarda casi 60 veces más en cargar que el de 1,5B y acierta menos que el de 3B. Eso justifica la tabla de frases, que con la misma carta acierta los 7 platos con los dos."""

# Lo que queda de la comparación en el cuaderno de entrega: solo el resultado.
COMPARACION_EN_LA_ENTREGA = (
    "#### Comparación de modelos\n\n"
    "La misma carta preparada, solo con el LLM y sin la tabla de frases, con Qwen2.5-1.5B (el de la base), "
    "Qwen2.5-3B y Qwen2.5-7B en 4 bits. Es solo una comparación, y su código está en "
    "`cuadernos/comparar_modelos.ipynb`, que no se entrega.\n\n" + RESULTADO_COMPARACION
)

NOMBRES = {"lucia": "Lucía", "tom": "Tom"}


def celda_markdown(texto: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": texto.splitlines(keepends=True)}


def celda_codigo(codigo: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": codigo.splitlines(keepends=True),
    }


def llamada_ver_ejemplo(audio: str, perfil: str, esperado: str, imagen: str | None = None,
                        colores: list | None = None, real: list | None = None) -> str:
    """Código de la celda de un ejemplo. La imagen, los colores y el sitio real solo se pasan si el ejemplo los tiene."""
    con_imagen = f", imagen={imagen!r}" if imagen else ""
    con_colores = f", colores={[tuple(c) for c in colores]!r}" if colores else ""
    con_real = f", real={tuple(real)!r}" if real else ""
    return f"ver_ejemplo({audio!r}, {perfil!r}, esperado={esperado!r}{con_imagen}{con_colores}{con_real})"


EMOJI = {"verde": "🟢", "amarillo": "🟡", "rojo": "🔴", "gris": "⚪"}


def tabla_de_colores(ejemplos: list[dict]) -> str:
    """La tabla de lo que tiene que salir con la carta preparada, un plato por fila."""
    quienes = [NOMBRES[e["perfil"]] for e in ejemplos]
    filas = ["| Plato | " + " | ".join(quienes) + " |", "|---|" + "---|" * len(quienes)]
    for i, (nombre, _) in enumerate(ejemplos[0]["esperado"]):
        colores = [EMOJI[e["esperado"][i][1]] + " " + e["esperado"][i][1] for e in ejemplos]
        filas.append(f"| {i + 1}. {nombre} | " + " | ".join(colores) + " |")
    return "\n".join(filas)


def celdas_de_la_carta(raiz: Path) -> list[dict]:
    """La carta sin sustos en dos partes, cómo funciona con una carta preparada
    y pruebas con cartas reales de Roma, y al final el cartel del criterio 9."""
    carta = json.loads((raiz / CARTA).read_text(encoding="utf-8"))
    como = carta["como_funciona"]
    celdas = [
        celda_markdown(
            "## La carta sin sustos\n\n"
            "Cada ejemplo enseña lo que dice Unlost, la foto marcada (también en `salidas/`, con el nombre "
            "del audio y el de la foto) y su línea de registro, con el color y el motivo de cada plato."
        ),
        celda_markdown(
            "### Cómo funciona\n\n"
            "`carta_preparada.png` es una carta de prueba hecha por nosotros, no la de un restaurante. "
            "La hicimos para que salgan los cuatro colores y se vea cada regla. Lucía es celíaca, vegetariana "
            "y tiene 15 € por plato. Tom tiene alergia a los frutos secos y 12 £ por plato (unos 14,40 €). "
            "Con la misma carta, a cada uno le tiene que salir esto.\n\n" + tabla_de_colores(como)
        ),
        celda_markdown(INTENTO_QWEN),
        celda_markdown(TABLA_DE_FRASES),
    ]
    for ejemplo in como:
        celdas.append(celda_markdown(f"#### {NOMBRES[ejemplo['perfil']]} dice «{ejemplo['frase']}»"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(
            ejemplo["audio"], ejemplo["perfil"], "carta", ejemplo["imagen"], ejemplo["esperado"])))
    celdas.append(celda_markdown(COMPARACION_EN_LA_ENTREGA))

    celdas.append(celda_markdown(
        "### Pruebas con cartas reales de Roma\n\n"
        "Fotos de cartas de verdad, hechas en Roma, con la pregunta de Lucía, y Rione 13 también con la de "
        "Tom, que tiene alergia a los frutos secos y lee la carta en inglés. Aquí no hay colores "
        "esperados. Se ve qué hace Unlost con cartas que no hemos preparado nosotros, con sus "
        "columnas, sus fotos torcidas y sus leyendas de alérgenos.\n\n"
        "**Límite conocido.** En la carta de Mama Eat los platos vegetarianos llevan un icono de hoja, "
        "y el OCR no lee iconos. Para Lucía la carta no dice que sean vegetarianos y salen grises.\n\n"
        "**Límite conocido.** Rione 13 tiene cuatro columnas y la foto está en ángulo, así que el OCR mezcla "
        "platos de columnas distintas y lee mal los nombres. Su leyenda de alérgenos mide unos 8 píxeles de "
        "alto y el OCR no la lee ni ampliada, así que los números de los platos no se pueden usar.\n\n"
        "**Límite conocido.** Voglia di Pizza sí tiene la leyenda legible. El OCR lee «(1) glutine» y lo "
        "aplica al tiramisù, pero a Lucía le sale gris igualmente, porque la carta no dice si es vegetariano "
        "y la leyenda solo habla de alérgenos. Además la parmigiana sale como no vegetariana, porque el OCR "
        "le pega un «Pollo» que es de otra línea."
    ))
    for real in carta["cartas_reales"]:
        celdas.append(celda_markdown(f"#### {real['restaurante']} · {NOMBRES[real['perfil']]}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(real["audio"], real["perfil"], "carta", real["imagen"])))

    cartel = carta["cartel"]
    celdas.append(celda_markdown(
        f"### Criterio {cartel['criterio']} · Un cartel del metro\n\n"
        f"{NOMBRES[cartel['perfil']]} dice «{cartel['frase']}» mirando un cartel del metro de Roma. "
        "No es una carta, así que Unlost lo tiene que decir y pedir otra foto, sin inventarse platos."
    ))
    celdas.append(celda_codigo(llamada_ver_ejemplo(cartel["audio"], cartel["perfil"], "carta", cartel["imagen"])))
    return celdas


DONDE_INTRO = (
    "## ¿Dónde estoy?\n\n"
    "El viajero hace una foto de lo que tiene delante y pregunta dónde está, sin GPS. GeoCLIP da los 3 "
    "puntos más probables de la foto. Si alguno de los otros dos cae a más de 25 km del primero, Unlost "
    "duda y pide una foto de algo reconocible. Si no, Nominatim (OpenStreetMap) pone nombre al primer "
    "punto, la ciudad y el barrio en el idioma del perfil, y el mapa con los 3 puntos queda en `salidas/`. "
    "La probabilidad de GeoCLIP no sirve para dudar, porque sale baja siempre (de 0,006 a 0,012).\n\n"
    "Las coordenadas reales de cada foto solo las usa este cuaderno, para decir a cuántos km cae el punto. "
    "Unlost no las conoce."
)
DONDE_LIMITES = (
    "### Límites de ¿Dónde estoy?\n\n"
    "**Lo que salió en Colab (T4), 08/12.** Panteón a 0,6 km, Trevi a 2,2 km, Alfama a 0,8 km, Callao (foto "
    "nuestra) a 0,2 km y el Vicolo del Cedro a 0,3 km. Brașov (foto nuestra) cayó en Lecco, en Italia, a "
    "1.256 km. La duda no saltó en ninguna foto.\n\n"
    "**Acierta la zona, no la calle.** GeoCLIP elige entre 100.000 puntos de su galería y se equivoca "
    "en uno o dos km aunque acierte, así que Unlost dice el barrio y nunca el monumento más cercano.\n\n"
    "**Los 3 puntos salen siempre juntos, también cuando se equivoca.** En las seis fotos los 3 mejores "
    "puntos de GeoCLIP cayeron cerca unos de otros, y Unlost no dudó en ninguna. Con Brașov cayeron a "
    "0,5 km entre sí, en Lecco, con la probabilidad más alta de todas (0,038), y Unlost dijo un sitio "
    "equivocado sin dudar. La regla de los 25 km no puede cazar un error seguro.\n\n"
    "**Con un sitio genérico puede perderse.** Una calle sin nada propio se parece a muchas otras. El "
    "Vicolo del Cedro lo acertó a 0,3 km, pero Brașov, una vista de una ciudad sin nada famoso, la "
    "mandó a otro país.\n\n"
    "**Las fotos famosas pueden estar en su entrenamiento.** GeoCLIP aprendió con millones de fotos de "
    "internet con su posición, y las del Panteón, Trevi o el tranvía 28 son de Wikimedia Commons. "
    "Acertarlas puede ser memoria. Por eso hay dos fotos nuestras, la de Callao y la de Brașov, que no "
    "están en internet y GeoCLIP no ha podido ver al entrenarse. Acertó una y falló la otra.\n\n"
    "**Un país sin ciudad.** El punto de Trevi cayó dentro del Vaticano, que es un país sin ciudad, y "
    "Nominatim solo dio el país y el barrio. Unlost decía «Estás aquí». Desde el 08/12 dice el país, "
    "«Estás en Ciudad del Vaticano»."
)


def celdas_de_donde(raiz: Path) -> list[dict]:
    """¿Dónde estoy?, una celda por foto con su crédito, y al final los límites (criterio 5)."""
    celdas = [celda_markdown(DONDE_INTRO)]
    for ejemplo in json.loads((raiz / DONDE).read_text(encoding="utf-8")):
        credito = f"Foto de {ejemplo['credito']}." if ejemplo["credito"] else "Foto nuestra, que no está en internet."
        celdas.append(celda_markdown(
            f"#### Criterio {ejemplo['criterio']} · {ejemplo['sitio']} · {NOMBRES[ejemplo['perfil']]}\n\n{credito}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(
            ejemplo["audio"], ejemplo["perfil"], "donde", ejemplo["imagen"], real=ejemplo["real"])))
    celdas.append(celda_markdown(DONDE_LIMITES))
    return celdas


CONTROL_INTRO = (
    "## Control de seguridad\n\n"
    "El viajero mira la bandeja al dejarla en el escáner y otra vez al recogerla. OWLv2 dice dónde hay "
    "objetos, CLIP pone nombre a cada uno y DINOv2 da un vector de cada recorte. La primera foto se guarda "
    "en `salidas/bandeja.json`. Con la segunda, cada objeto de antes se empareja con uno de después (sin "
    "repetir) y sale verde si se parece 0,45 o más, rojo si se parece menos de 0,35 y gris en medio. La "
    "foto marcada es la de antes, para que se vea en rojo lo que falta.\n\n"
    "Las fotos se hacen en este orden porque cada una de antes guarda la bandeja y la siguiente la compara. "
    "La celda siguiente borra la bandeja que quedara de otra ejecución."
)

CONTROL_LIMITES = (
    "### Límites del control\n\n"
    "**Lo que salió en Colab (T4), 09/12.** Las cuatro fotos dieron lo esperado. Con todo en la bandeja el "
    "parecido fue de 0,51 a 0,93 y Unlost dijo «Lo tienes todo». Sin las llaves, las llaves y los dos trozos "
    "del mando dieron 0, el resto de 0,90 a 0,98, y dijo «Te faltan las llaves y el mando del coche». En "
    "local había salido casi igual (0,52 a 0,93).\n\n"
    "**Un objeto sale en varias cajas.** El llavero salió en tres (llaves y dos trozos del mando). Por voz "
    "se dice una vez cada nombre, pero en la foto se ven todas. Si un trozo no se vuelve a encontrar y está "
    "pegado a un objeto que sí, sale gris y no rojo. Con estas fotos reducidas a 1.600 px pasa con un trozo "
    "del mando (0,26), y Unlost dice «Comprueba el mando del coche» en vez de «Lo tienes todo».\n\n"
    "**Lo que OWLv2 no ve antes no se puede comprobar después.** Y un portátil no se detecta: ocupa más de "
    "un cuarto de la foto y se descarta como si fuera la bandeja.\n\n"
    "**De dos objetos iguales no se sabe cuál ha vuelto.** Si falta uno, se dice que falta, pero el rojo "
    "puede salir en el otro.\n\n"
    "**Los umbrales salen de una sola bandeja.** El mínimo de lo que estaba fue 0,46 y el umbral es 0,45, "
    "así que con otras fotos puede salir gris algo que está."
)


def celdas_de_control(raiz: Path) -> list[dict]:
    """El control de seguridad, una celda por foto en el orden en que se hacen, y al final los límites."""
    celdas = [celda_markdown(CONTROL_INTRO), celda_codigo("borrar_bandeja(CARPETA_SALIDAS)")]
    for ejemplo in json.loads((raiz / CONTROL).read_text(encoding="utf-8")):
        celdas.append(celda_markdown(
            f"#### Criterio {ejemplo['criterio']} · {ejemplo['momento']} · {NOMBRES[ejemplo['perfil']]}\n\n"
            f"Se espera: {ejemplo['se_espera']}."))
        celdas.append(celda_codigo(llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], "control", ejemplo["imagen"])))
    celdas.append(celda_markdown(CONTROL_LIMITES))
    return celdas


def sin_imports_internos(codigo: str) -> str:
    # En el notebook todo vive en el mismo espacio de nombres, así que los
    # imports entre archivos de unlost sobran. Por eso se escriben en una línea.
    lineas = codigo.splitlines(keepends=True)
    return "".join(l for l in lineas if not l.startswith("from unlost."))


def celdas_del_codigo(raiz: Path) -> list[dict]:
    """La instalación y un título y una celda por archivo de unlost/, en orden."""
    celdas = [celda_codigo(INSTALACION)]
    for numero, nombre in enumerate(ORDEN, start=1):
        codigo = (raiz / "unlost" / f"{nombre}.py").read_text(encoding="utf-8")
        descripcion = ast.get_docstring(ast.parse(codigo)) or ""
        celdas.append(celda_markdown(f"## {numero}. `{nombre}.py`\n\n{descripcion}"))
        celdas.append(celda_codigo(sin_imports_internos(codigo)))
    return celdas


def notebook(celdas: list[dict]) -> dict:
    return {
        "cells": celdas,
        "metadata": {
            "accelerator": "GPU",
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 4,
    }


def construir_comparacion(raiz: Path = RAIZ) -> dict:
    """El cuaderno aparte de la comparación de modelos. No se entrega."""
    celdas = [celda_markdown(
        "# Unlost · comparación de modelos\n\n"
        "No se entrega. Pasa la carta preparada por Qwen2.5-1.5B, Qwen2.5-3B y Qwen2.5-7B en 4 bits, solo con "
        "el LLM y sin la tabla de frases, y saca cuántos platos de 7 acierta cada uno con Lucía y con Tom y "
        "cuánto tarda en cargar. Se genera con `scripts/exportar_notebook.py` y hay que ejecutarlo con GPU."
    )]
    celdas += celdas_del_codigo(raiz)
    celdas += [celda_markdown("## Comparación"), celda_codigo(SUBIR_EJEMPLOS), celda_codigo(INSTALAR_4_BITS),
               celda_codigo(COMPARAR_MODELOS + "\n\ncomparar_modelos()\n")]
    return notebook(celdas)


def construir_notebook(raiz: Path = RAIZ) -> dict:
    celdas = [
        celda_markdown(
            "# Unlost\n\n"
            "*Never lost in translation.* Asistente de viaje para gafas de realidad aumentada.\n\n"
            "Este notebook se genera con `scripts/exportar_notebook.py` a partir del repositorio. "
            "Hay que ejecutarlo con GPU."
        ),
    ]
    celdas += celdas_del_codigo(raiz)

    celdas.append(
        celda_markdown(
            "## Demo\n\n"
            "Un ejemplo por criterio de aceptación de elegir funcionalidad. Los audios están en "
            "`ejemplos/`. Si no están en Colab, la celda siguiente pide subirlos. "
            "Cada respuesta hablada queda en `salidas/` con el nombre de su audio.\n\n"
            + LIMITE_CLASIFICADOR_DEMO
        )
    )
    celdas.append(celda_codigo(SUBIR_EJEMPLOS))
    celdas.append(celda_codigo(VER_EJEMPLO))
    ejemplos = json.loads((raiz / EJEMPLOS).read_text(encoding="utf-8"))
    for ejemplo in ejemplos:
        quien = NOMBRES[ejemplo["perfil"]]
        celdas.append(celda_markdown(f"### Criterio {ejemplo['criterio']} · {quien} dice «{ejemplo['frase']}»"))
        celdas.append(
            celda_codigo(
                llamada_ver_ejemplo(ejemplo["audio"], ejemplo["perfil"], ejemplo["esperado"], ejemplo.get("imagen"))
            )
        )

    celdas += celdas_de_la_carta(raiz)
    celdas += celdas_de_donde(raiz)
    celdas += celdas_de_control(raiz)

    celdas.append(
        celda_markdown(
            "## Prueba a ciegas\n\n"
            "Audios grabados sin frase escrita en ningún sitio. Lo que dice cada uno solo lo sabe "
            "Whisper, así que aquí se ve si Unlost acierta con frases que no se usaron al programarlo.\n\n"
            + LIMITE_CLASIFICADOR_CIEGAS
        )
    )
    libres = json.loads((raiz / LIBRES).read_text(encoding="utf-8"))
    for numero, libre in enumerate(libres, start=1):
        audio = (LIBRES.parent / libre["audio"]).as_posix()
        celdas.append(celda_markdown(f"### Libre {numero} · {NOMBRES[libre['perfil']]}"))
        celdas.append(celda_codigo(llamada_ver_ejemplo(audio, libre["perfil"], libre["esperado"])))

    return notebook(celdas)


def exportar(salida: Path = SALIDA, raiz: Path = RAIZ, construir=construir_notebook) -> Path:
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(construir(raiz), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return salida


if __name__ == "__main__":
    ruta = exportar(Path(sys.argv[1]) if len(sys.argv) > 1 else SALIDA)
    print(f"Notebook escrito en {ruta}")
    print(f"Comparación de modelos escrita en {exportar(SALIDA_COMPARACION, construir=construir_comparacion)}")
