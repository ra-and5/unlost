"""Un test por criterio de aceptación de elegir funcionalidad (1 a 10), con modelos de mentira."""

import json
from pathlib import Path

import pytest

from unlost.asistente import ModelosCarta, ModelosControl, ModelosDonde, ModelosPlato, atender
from unlost.cambio import FECHA_FIJO
from unlost.control import Objeto
from unlost.carta import FRASES
from unlost.perfil import PERFILES_DEMO
from unlost.plato import leer_pendiente

LUCIA = PERFILES_DEMO["lucia"]  # español
TOM = PERFILES_DEMO["tom"]      # inglés

SEGURIDADES = {
    "carta": {"carta": 0.92, "control": 0.03, "donde": 0.03, "ninguna": 0.02},
    "control": {"carta": 0.03, "control": 0.92, "donde": 0.02, "ninguna": 0.03},
    "donde": {"carta": 0.03, "control": 0.03, "donde": 0.89, "ninguna": 0.05},
    "ninguna": {"carta": 0.05, "control": 0.05, "donde": 0.05, "ninguna": 0.85},
    "duda": {"carta": 0.03, "control": 0.48, "donde": 0.45, "ninguna": 0.04},
}


class Modelos:
    """Whisper, LLM y gTTS de mentira que apuntan lo que reciben."""

    def __init__(self, frase, seguridades):
        self.frase, self.seguridades = frase, seguridades
        self.idioma_transcripcion = None
        self.dicho = None

    def transcribir(self, audio, idioma):
        self.idioma_transcripcion = idioma
        return self.frase

    def puntuar(self, frase):
        assert frase == self.frase
        return self.seguridades

    def hablar(self, texto, idioma, ruta):
        self.dicho = (texto, idioma)
        Path(ruta).write_text(texto, encoding="utf-8")
        return ruta


def pedir(frase, caso, perfil, tmp_path, audio="ejemplos/pregunta.wav", imagen=None):
    modelos = Modelos(frase, SEGURIDADES[caso])
    respuesta = atender(
        audio,
        perfil,
        imagen=imagen,
        transcribir=modelos.transcribir,
        puntuar=modelos.puntuar,
        hablar=modelos.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"),
        carpeta_salidas=str(tmp_path / "salidas"),
    )
    return respuesta, modelos


def lineas_del_registro(tmp_path):
    texto = (tmp_path / "registro.jsonl").read_text(encoding="utf-8")
    return [json.loads(linea) for linea in texto.splitlines()]


def test_criterio_1_carta(tmp_path):
    respuesta, _ = pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    assert respuesta.eleccion == "carta"


def test_criterio_2_la_cinta_no_la_hace(tmp_path):
    respuesta, _ = pedir("¿ya sale mi maleta?", "ninguna", LUCIA, tmp_path)
    assert respuesta.eleccion == "ninguna"
    assert respuesta.texto.startswith("Eso no lo sé hacer.")


@pytest.mark.parametrize("frase", ["mira la bandeja", "¿está todo en la bandeja?"])
def test_criterio_3_control(frase, tmp_path):
    respuesta, _ = pedir(frase, "control", LUCIA, tmp_path)
    assert respuesta.eleccion == "control"


def test_criterio_4_carta_en_ingles(tmp_path):
    respuesta, modelos = pedir("what can I eat here?", "carta", TOM, tmp_path)
    assert respuesta.eleccion == "carta"
    assert respuesta.texto == FRASES["en"]["sin_foto"]
    assert modelos.idioma_transcripcion == "en"


def test_criterio_5_ninguna(tmp_path):
    respuesta, _ = pedir("¿qué tiempo hace mañana?", "ninguna", LUCIA, tmp_path)
    assert respuesta.eleccion == "ninguna"
    assert respuesta.texto.startswith("Eso no lo sé hacer.")
    for cosa in ("carta", "bandeja", "dónde estás"):
        assert cosa in respuesta.texto
    assert "cinta" not in respuesta.texto


def test_criterio_6_mira_mi_maleta_no_la_hace(tmp_path):
    respuesta, _ = pedir("mira mi maleta", "ninguna", LUCIA, tmp_path)
    assert respuesta.eleccion == "ninguna"
    assert respuesta.texto.startswith("Eso no lo sé hacer.")


def test_duda_entre_dos_funcionalidades(tmp_path):
    respuesta, _ = pedir("mira esto", "duda", LUCIA, tmp_path)
    assert respuesta.eleccion == "duda"
    assert respuesta.texto == (
        "No estoy seguro de lo que me pides. "
        "¿Quieres que mire si está todo en tu bandeja o que te diga dónde estás?"
    )


def test_criterio_7_transcribe_en_espanol(tmp_path):
    _, modelos = pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    assert modelos.idioma_transcripcion == "es"


def test_me_he_dejado_algo_en_la_bandeja_es_control(tmp_path):
    # La frase del ejemplo del criterio 7 en la demo (supuesto 2 del design).
    respuesta, _ = pedir("¿Me he dejado algo en la bandeja?", "control", LUCIA, tmp_path)
    assert respuesta.eleccion == "control"


def test_criterio_8_registro(tmp_path):
    pedir("¿qué tiempo hace mañana?", "ninguna", LUCIA, tmp_path)
    lineas = lineas_del_registro(tmp_path)
    assert len(lineas) == 1

    entrada = lineas[0]
    assert entrada["oido"] == "¿qué tiempo hace mañana?"
    assert entrada["idioma"] == "es"
    assert entrada["eleccion"] == "ninguna"
    assert entrada["seguridades"] == SEGURIDADES["ninguna"]
    assert "ninguna" in entrada["motivo"]
    assert set(entrada["modelos"]) == {"transcripcion", "clasificacion", "voz"}
    assert entrada["respuesta"].startswith("Eso no lo sé hacer.")
    assert entrada["imagen"] is None
    assert entrada["audio_respuesta"] == str(tmp_path / "salidas" / "pregunta.mp3")
    assert "fecha" in entrada


def test_el_registro_guarda_cuanto_tarda_cada_paso(tmp_path):
    pedir("¿qué tiempo hace mañana?", "ninguna", LUCIA, tmp_path)
    tiempos = lineas_del_registro(tmp_path)[0]["tiempos"]
    assert list(tiempos) == ["oir", "entender", "hacer", "hablar"]
    assert all(isinstance(segundos, float) and segundos >= 0 for segundos in tiempos.values())


def test_la_imagen_llega_al_registro(tmp_path):
    pedir("¿dónde estoy?", "ninguna", LUCIA, tmp_path, imagen="ejemplos/paseo.mp4")
    assert lineas_del_registro(tmp_path)[0]["imagen"] == "ejemplos/paseo.mp4"


def test_criterio_9_contesta_en_voz_alta_en_espanol(tmp_path):
    respuesta, modelos = pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    assert modelos.dicho == (FRASES["es"]["sin_foto"], "es")
    assert respuesta.audio == str(tmp_path / "salidas" / "pregunta.mp3")


def test_criterio_10_donde(tmp_path):
    # Sin foto, Unlost la pide (supuesto 7 de f2-donde).
    respuesta, _ = pedir("¿Dónde estoy?", "donde", LUCIA, tmp_path)
    assert respuesta.eleccion == "donde"
    assert respuesta.texto == "Hazle una foto a lo que tienes delante y te digo dónde estás."


def test_dos_peticiones_no_se_pisan(tmp_path):
    pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path, audio="ejemplos/c1_que_puedo_comer.wav")
    pedir("¿qué tiempo hace mañana?", "ninguna", LUCIA, tmp_path, audio="ejemplos/c5_que_tiempo_hace.wav")

    salidas = tmp_path / "salidas"
    assert (salidas / "c1_que_puedo_comer.mp3").read_text(encoding="utf-8") == FRASES["es"]["sin_foto"]
    assert (salidas / "c5_que_tiempo_hace.mp3").read_text(encoding="utf-8").startswith("Eso no lo sé hacer.")
    assert [e["audio_respuesta"] for e in lineas_del_registro(tmp_path)] == [
        str(salidas / "c1_que_puedo_comer.mp3"),
        str(salidas / "c5_que_tiempo_hace.mp3"),
    ]


def test_sin_internet_devuelve_el_texto_y_lo_registra(tmp_path):
    def hablar_sin_internet(texto, idioma, ruta):
        raise ConnectionError("no hay conexión con Google")

    modelos = Modelos("¿qué puedo comer aquí?", SEGURIDADES["carta"])
    respuesta = atender(
        "pregunta.wav",
        LUCIA,
        transcribir=modelos.transcribir,
        puntuar=modelos.puntuar,
        hablar=hablar_sin_internet,
        ruta_registro=str(tmp_path / "registro.jsonl"),
        carpeta_salidas=str(tmp_path / "salidas"),
    )
    assert respuesta.texto == FRASES["es"]["sin_foto"]
    assert respuesta.audio is None

    entrada = json.loads((tmp_path / "registro.jsonl").read_text(encoding="utf-8"))
    assert entrada["respuesta"] == FRASES["es"]["sin_foto"]
    assert entrada["error_voz"] == "ConnectionError: no hay conexión con Google"
    assert entrada["audio_respuesta"] is None


def test_con_voz_el_registro_no_tiene_error(tmp_path):
    pedir("¿qué puedo comer aquí?", "carta", LUCIA, tmp_path)
    entrada = json.loads((tmp_path / "registro.jsonl").read_text(encoding="utf-8"))
    assert entrada["error_voz"] is None


# La carta con foto (Historia 2), con Qwen3-VL, LLM y cambio de mentira.

CARTA_ROMANA = {
    "idioma": "it", "moneda": "€",
    "platos": [
        {"nombre": "Cacio e pepe", "precio": 12, "alergenos": "7", "descripcion": "pecorino, pepe nero",
         "vegetariano": "sí", "ingrediente": None, "bbox_2d": [50, 100, 950, 180]},
        {"nombre": "Risotto ai funghi", "precio": 18, "alergenos": "7, 9", "descripcion": "porcini",
         "vegetariano": "sí", "ingrediente": None, "bbox_2d": [50, 200, 950, 280]},
        {"nombre": "Carbonara", "precio": 13, "alergenos": "1, 3, 7", "descripcion": "guanciale, uovo, pecorino",
         "vegetariano": "no", "ingrediente": "guanciale", "bbox_2d": [50, 300, 950, 380]},
        {"nombre": "Tagliatelle ai funghi", "precio": 11, "alergenos": None, "descripcion": "funghi porcini",
         "vegetariano": "sí", "ingrediente": None, "bbox_2d": [50, 400, 950, 480]},
    ],
}


def modelos_carta(carta=CARTA_ROMANA, cambio_falla=False):
    def leer(imagen):
        texto = carta if isinstance(carta, str) else json.dumps(carta, ensure_ascii=False)
        return texto, {"carga_s": 30.0, "lectura_s": 12.5}

    def tipicos(nombres, cocina):
        return ["Cacio e pepe"] if cocina == "italiana" else []

    def pedir_cambio(de, a):
        if cambio_falla:
            raise OSError("sin conexión")
        return {"date": "2026-12-04", "rates": {a: 0.83413}}

    return ModelosCarta(leer, tipicos, pedir_cambio)


def con(**cambios):
    """La carta romana con un plato cambiado, por su posición."""
    carta = json.loads(json.dumps(CARTA_ROMANA))
    for posicion, campos in cambios.items():
        carta["platos"][int(posicion[1:])].update(campos)
    return carta


@pytest.fixture
def foto_carta(tmp_path):
    Image = pytest.importorskip("PIL.Image")
    ruta = tmp_path / "carta_roma.jpg"
    Image.new("RGB", (400, 420), "white").save(ruta)
    return str(ruta)


def pedir_carta(perfil, tmp_path, foto, modelos=None, audio="ejemplos/c11_que_puedo_pedir.wav"):
    m = Modelos("¿Qué puedo pedir?", SEGURIDADES["carta"])
    respuesta = atender(
        audio, perfil, imagen=foto,
        transcribir=m.transcribir, puntuar=m.puntuar, hablar=m.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"),
        carpeta_salidas=str(tmp_path / "salidas"),
        modelos_carta=modelos or modelos_carta(),
    )
    return respuesta, lineas_del_registro(tmp_path)[-1]


def test_carta_lucia_colores_recomendacion_y_foto_marcada(tmp_path, foto_carta):
    respuesta, entrada = pedir_carta(LUCIA, tmp_path, foto_carta)
    assert respuesta.texto == (
        "Te recomiendo el 1, Cacio e pepe, típico de Italia: "
        "es vegetariano y no lleva gluten según la carta, y cuesta 12 €. "
        "Si quieres ver cómo es alguno, dime su número. "
        "Confírmalo con el camarero antes de pedir."
    )
    assert respuesta.imagen_respuesta == str(tmp_path / "salidas" / "c11_que_puedo_pedir_carta_roma.jpg")
    assert Path(respuesta.imagen_respuesta).is_file()
    colores = {p["nombre"]: p["color"] for p in entrada["carta"]["platos"]}
    assert colores == {"Cacio e pepe": "verde", "Risotto ai funghi": "amarillo",
                       "Carbonara": "rojo", "Tagliatelle ai funghi": "gris"}



def test_plato_criterio_1_los_verdes_numerados_quedan_como_pregunta_pendiente(tmp_path, foto_carta):
    respuesta, entrada = pedir_carta(TOM, tmp_path, foto_carta)
    assert "number 1, Cacio e pepe" in respuesta.texto and "number 2, Carbonara" in respuesta.texto
    assert leer_pendiente(str(tmp_path / "salidas")) == [
        {"numero": 1, "nombre": "Cacio e pepe", "descripcion": "pecorino, pepe nero"},
        {"numero": 2, "nombre": "Carbonara", "descripcion": "guanciale, uovo, pecorino"},
    ]
    numeros = [p["numero"] for p in entrada["carta"]["platos"]]
    assert numeros == [1, None, 2, None]


def test_plato_criterio_5_sin_verdes_no_pregunta_ni_queda_nada_pendiente(tmp_path, foto_carta):
    pedir_carta(TOM, tmp_path, foto_carta)
    sin_verdes = con(p0={"alergenos": "1, 7"})
    respuesta, _ = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(sin_verdes))
    assert "dime su número" not in respuesta.texto
    assert leer_pendiente(str(tmp_path / "salidas")) is None


def test_criterio_10_cada_plato_en_el_registro_con_lo_que_leyo_el_modelo(tmp_path, foto_carta):
    _, entrada = pedir_carta(LUCIA, tmp_path, foto_carta)
    carta = entrada["carta"]
    assert carta["modelo_carta"] == "Qwen/Qwen3-VL-4B-Instruct"
    assert carta["tiempos"] == {"carga_s": 30.0, "lectura_s": 12.5}
    assert (carta["idioma_carta"], carta["moneda_carta"], carta["respuesta_cortada"]) == ("it", "EUR", False)
    assert carta["cambio"]["origen"] == "sin cambio"
    carbonara, tagliatelle = carta["platos"][2], carta["platos"][3]
    assert carbonara["motivo"] == "rojo: la carta dice que lleva gluten"
    assert carbonara["citas"] == {"gluten": "1, 3, 7 · 1 gluten", "vegetariana": "guanciale"}
    assert tagliatelle == {
        "nombre": "Tagliatelle ai funghi", "numero": None, "precio": "11 €", "color": "gris",
        "motivo": "gris: la carta no dice si lleva gluten",
        "citas": {"vegetariana": "vegetariano según Qwen3-VL"}, "preguntas": ["Questo piatto contiene glutine?"],
        "descripcion": "funghi porcini", "alergenos_escritos": None, "alergenos": [], "ignorados": [],
        "vegetariano": "sí", "ingrediente": None, "ingrediente_en_el_plato": None, "caja": [20, 168, 380, 202],
    }


def test_criterio_4_lo_ignorado_queda_en_el_registro(tmp_path, foto_carta):
    _, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(con(p0={"alergenos": "4pz, 7"})))
    cacio = entrada["carta"]["platos"][0]
    assert (cacio["color"], cacio["alergenos"], cacio["ignorados"]) == ("verde", [7], ["4pz"])


def test_criterio_6_el_ingrediente_que_no_esta_en_el_plato_deja_gris(tmp_path, foto_carta):
    parmigiana = {"nombre": "Parmigiana", "descripcion": "melanzane, mozzarella", "vegetariano": "no",
                  "ingrediente": "pollo", "alergenos": "7"}
    _, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(con(p0=parmigiana)))
    plato = entrada["carta"]["platos"][0]
    assert (plato["color"], plato["ingrediente"], plato["ingrediente_en_el_plato"]) == ("gris", "pollo", False)
    assert plato["preguntas"] == ["Questo piatto è vegetariano?"]


def test_criterio_5_tom_ve_los_precios_en_libras_y_el_aviso_en_ingles(tmp_path, foto_carta):
    respuesta, entrada = pedir_carta(TOM, tmp_path, foto_carta)
    precios = {p["nombre"]: p["precio"] for p in entrada["carta"]["platos"]}
    assert precios["Cacio e pepe"] == "12 € ≈ 10.01 £"
    assert entrada["carta"]["cambio"] == {"origen": "web", "fecha": "2026-12-04", "tipo": 0.83413}
    # Tom va a Lisboa, pero la carta está en italiano, así que se pregunta por la cocina italiana.
    assert respuesta.texto.startswith("I recommend number 1, Cacio e pepe, a typical Italian dish: it has no nuts according "
                                      "to the menu, and it costs 12 € ≈ 10.01 £.")
    assert respuesta.texto.endswith(" Check with the waiter before you order.")
    assert [p["color"] for p in entrada["carta"]["platos"]] == ["verde", "amarillo", "verde", "gris"]


def test_criterio_6_sin_web_del_cambio_sigue_y_lo_apunta(tmp_path, foto_carta):
    respuesta, entrada = pedir_carta(TOM, tmp_path, foto_carta, modelos_carta(cambio_falla=True))
    assert entrada["carta"]["cambio"]["origen"] == "fijo"
    assert entrada["carta"]["cambio"]["fecha"] == FECHA_FIJO
    assert respuesta.imagen_respuesta is not None


def test_criterio_9_un_cartel_del_metro_pide_otra_foto_sin_aviso_del_camarero(tmp_path, foto_carta):
    respuesta, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta({"platos": []}))
    assert respuesta.texto == FRASES["es"]["no_vale"]
    assert respuesta.imagen_respuesta is None
    assert entrada["carta"]["foto_no_vale"] == "el modelo no encontró ningún plato"
    assert entrada["carta"]["respuesta_modelo"] == '{"platos": []}'


def test_si_el_modelo_falla_lo_trata_como_foto_que_no_vale(tmp_path, foto_carta):
    roto = modelos_carta()
    roto.leer = lambda imagen: (_ for _ in ()).throw(RuntimeError("CUDA out of memory"))
    respuesta, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, roto)
    assert respuesta.texto == FRASES["es"]["no_vale"]
    assert entrada["carta"]["foto_no_vale"] == "el modelo falló, RuntimeError: CUDA out of memory"


def test_un_plato_sin_caja_se_dice_pero_no_se_pinta(tmp_path, foto_carta, monkeypatch):
    import unlost.asistente as asistente

    pintadas = []
    monkeypatch.setattr(asistente, "marcar", lambda foto, marcas, salida: pintadas.extend(marcas) or salida)
    respuesta, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(con(p0={"bbox_2d": None})))
    assert "Cacio e pepe" in respuesta.texto
    assert entrada["carta"]["platos"][0]["caja"] is None
    assert len(pintadas) == 3


def test_un_verde_sin_precio_lleva_solo_su_numero(tmp_path, foto_carta, monkeypatch):
    import unlost.asistente as asistente

    pintadas = []
    monkeypatch.setattr(asistente, "marcar", lambda foto, marcas, salida: pintadas.extend(marcas) or salida)
    pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(con(p0={"precio": None})))
    assert pintadas[0].etiqueta == "1"


def test_un_gris_lleva_solo_la_interrogacion_y_la_pregunta_va_al_registro(tmp_path, foto_carta, monkeypatch):
    import unlost.asistente as asistente

    pintadas = []
    monkeypatch.setattr(asistente, "marcar", lambda foto, marcas, salida: pintadas.extend(marcas) or salida)
    _, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta())
    tagliatelle = entrada["carta"]["platos"][3]
    assert tagliatelle["color"] == "gris" and tagliatelle["preguntas"]
    assert pintadas[3].etiqueta == "?"


def test_una_respuesta_cortada_se_apunta(tmp_path, foto_carta):
    completa = json.dumps(CARTA_ROMANA, ensure_ascii=False)
    cortada = completa[:completa.index("Tagliatelle")]
    _, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(cortada))
    assert entrada["carta"]["respuesta_cortada"] is True
    assert [p["nombre"] for p in entrada["carta"]["platos"]] == ["Cacio e pepe", "Risotto ai funghi", "Carbonara"]


def test_carta_sin_simbolo_de_moneda_lo_dice(tmp_path, foto_carta):
    sin_moneda = dict(CARTA_ROMANA, moneda=None)
    respuesta, entrada = pedir_carta(LUCIA, tmp_path, foto_carta, modelos_carta(sin_moneda))
    assert respuesta.texto.endswith("No sé en qué moneda están los precios de la carta. "
                                    "Si quieres ver cómo es alguno, dime su número. "
                                    "Confírmalo con el camarero antes de pedir.")
    assert entrada["carta"]["moneda_carta"] is None


def test_si_no_pide_la_carta_no_la_lee(tmp_path, foto_carta):
    m = Modelos("¿qué tiempo hace mañana?", SEGURIDADES["ninguna"])
    respuesta = atender("ejemplos/c2.wav", LUCIA, imagen=foto_carta, transcribir=m.transcribir,
                        puntuar=m.puntuar, hablar=m.hablar, ruta_registro=str(tmp_path / "registro.jsonl"),
                        carpeta_salidas=str(tmp_path / "salidas"),
                        modelos_carta=ModelosCarta(leer=lambda i: pytest.fail("no es la carta")))
    assert respuesta.imagen_respuesta is None
    assert lineas_del_registro(tmp_path)[0]["carta"] is None


def test_la_misma_pregunta_con_dos_cartas_no_se_pisa(tmp_path, foto_carta):
    import shutil

    otra = str(Path(foto_carta).with_name("carta_lisboa.jpg"))
    shutil.copy(foto_carta, otra)
    primera, _ = pedir_carta(LUCIA, tmp_path, foto_carta)
    segunda, _ = pedir_carta(LUCIA, tmp_path, otra)
    assert primera.imagen_respuesta.endswith("c11_que_puedo_pedir_carta_roma.jpg")
    assert segunda.imagen_respuesta.endswith("c11_que_puedo_pedir_carta_lisboa.jpg")
    assert primera.audio != segunda.audio


# La carta preparada de la demo, con lo que tiene que devolver Qwen3-VL de ella
# y un LLM que no responde. Los colores salen solo de lo que decide el código.

RAIZ = Path(__file__).resolve().parent.parent
PREPARADA = str(RAIZ / "ejemplos" / "2-carta" / "carta_preparada.png")


def modelos_de_la_carta_preparada():
    respuesta = (Path(__file__).parent / "carta_preparada_qwen.json").read_text(encoding="utf-8")

    def sin_llm(*argumentos):
        raise RuntimeError("sin LLM")

    def sin_red(de, a):
        raise OSError("sin red")

    return ModelosCarta(lambda imagen: (respuesta, {}), sin_llm, sin_red)


@pytest.mark.parametrize("quien", ["lucia", "tom"])
def test_criterio_6_la_carta_preparada_da_los_colores_esperados(tmp_path, quien):
    ejemplo = next(e for e in json.loads((RAIZ / "ejemplos" / "carta.json").read_text(encoding="utf-8"))["como_funciona"]
                   if e["perfil"] == quien)
    perfil = LUCIA if quien == "lucia" else TOM
    _, entrada = pedir_carta(perfil, tmp_path, str(RAIZ / ejemplo["imagen"]), modelos_de_la_carta_preparada(),
                             ejemplo["audio"])
    platos = entrada["carta"]["platos"]
    assert [(p["nombre"], p["color"]) for p in platos] == [tuple(e) for e in ejemplo["esperado"]]
    assert entrada["carta"]["idioma_carta"] == "it"
    assert all(p["caja"] for p in platos)


def test_la_carta_preparada_explica_cada_color_con_la_carta(tmp_path):
    _, lucia = pedir_carta(LUCIA, tmp_path, PREPARADA, modelos_de_la_carta_preparada())
    tagliatelle, bucatini, abbacchio = (lucia["carta"]["platos"][i] for i in (2, 3, 5))
    assert tagliatelle["motivo"] == "gris: la carta no dice si lleva gluten"
    assert tagliatelle["preguntas"] == ["Questo piatto contiene glutine?"]
    assert bucatini["citas"] == {"gluten": "1, 3, 7 · 1 gluten", "vegetariana": "guanciale"}
    assert abbacchio["motivo"] == "rojo: la carta dice que no es vegetariana"
    _, tom = pedir_carta(TOM, tmp_path, PREPARADA, modelos_de_la_carta_preparada(), "ejemplos/c12_what_can_i_order.wav")
    assert tom["carta"]["platos"][2]["motivo"] == "gris: la carta no dice si lleva frutos secos"
    assert tom["carta"]["platos"][6]["citas"] == {"frutos secos": "1, 3, 7, 8 · 8 frutos de cáscara"}


# ¿Dónde estoy?

PANTEON = [(41.8986, 12.4769, 0.012), (41.8992, 12.4731, 0.008), (41.9009, 12.4833, 0.006)]
TRASTEVERE = [(50.94, 6.96, 0.004), (41.889, 12.469, 0.004), (48.85, 2.35, 0.003)]


def nominatim_de_roma(lat, lon, idioma):
    return {"address": {"quarter": "Pigna", "city": {"es": "Roma", "en": "Rome"}[idioma]}}


def modelos_donde(puntos=PANTEON, pedir_nombre=nominatim_de_roma, pinta=True):
    def pintar(puntos_, salida):
        if not pinta:
            raise OSError("sin conexión")
        Path(salida).write_bytes(b"png")
        return salida

    return ModelosDonde(lambda foto: list(puntos), pedir_nombre, pintar)


def pedir_donde(perfil, tmp_path, modelos=None, imagen="ejemplos/panteon.jpg", frase="¿Dónde estoy?"):
    voz = Modelos(frase, SEGURIDADES["donde"])
    respuesta = atender(
        "ejemplos/c10_donde_estoy.wav", perfil, imagen=imagen,
        transcribir=voz.transcribir, puntuar=voz.puntuar, hablar=voz.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"), carpeta_salidas=str(tmp_path / "salidas"),
        modelos_donde=modelos or modelos_donde(),
    )
    return respuesta, voz


def test_donde_criterio_2_lucia_en_el_panteon(tmp_path):
    respuesta, voz = pedir_donde(LUCIA, tmp_path)
    assert respuesta.eleccion == "donde"
    assert respuesta.texto == "Estás en Roma, cerca de Pigna."
    assert voz.dicho == ("Estás en Roma, cerca de Pigna.", "es")
    assert respuesta.imagen_respuesta == str(tmp_path / "salidas" / "c10_donde_estoy_panteon.png")
    assert Path(respuesta.imagen_respuesta).is_file()


def test_donde_criterio_2_tom_en_ingles(tmp_path):
    respuesta, voz = pedir_donde(TOM, tmp_path, frase="Where am I?")
    assert voz.dicho == ("You're in Rome, near Pigna.", "en")


def test_donde_criterio_4_duda_sin_nombrar_ningun_sitio_y_con_mapa(tmp_path):
    modelos = modelos_donde(TRASTEVERE, pedir_nombre=lambda *a: pytest.fail("no se pide nombre si duda"))
    respuesta, _ = pedir_donde(LUCIA, tmp_path, modelos, imagen="ejemplos/callejon.jpg")
    assert respuesta.texto.startswith("No estoy seguro de dónde estás.")
    assert respuesta.imagen_respuesta is not None
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["donde"]["duda"] is True
    assert "más de 25 km" in linea["donde"]["motivo"]


def test_donde_criterio_7_el_registro_guarda_los_puntos_la_duda_y_el_nombre(tmp_path):
    pedir_donde(LUCIA, tmp_path)
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["eleccion"] == "donde"
    bloque = linea["donde"]
    assert bloque["puntos"] == [{"lat": lat, "lon": lon, "probabilidad": p} for lat, lon, p in PANTEON]
    assert bloque["duda"] is False and "km o menos" in bloque["motivo"]
    assert bloque["distancia_max_km"] < 1
    assert (bloque["ciudad"], bloque["zona"], bloque["error_nombre"]) == ("Roma", "Pigna", None)
    assert bloque["mapa"].endswith("c10_donde_estoy_panteon.png") and bloque["error_mapa"] is None
    assert bloque["modelo"] == "GeoCLIP 1.3.0"
    assert linea["carta"] is None


def test_donde_sin_nominatim_dice_estas_aqui_con_el_mapa(tmp_path):
    def falla(lat, lon, idioma):
        raise OSError("sin conexión")

    respuesta, _ = pedir_donde(LUCIA, tmp_path, modelos_donde(pedir_nombre=falla))
    assert respuesta.texto == "Estás aquí."
    assert respuesta.imagen_respuesta is not None
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["donde"]["error_nombre"] == "Nominatim falló, OSError: sin conexión"


def test_donde_sin_mapa_contesta_igual_y_dice_por_que(tmp_path):
    respuesta, voz = pedir_donde(LUCIA, tmp_path, modelos_donde(pinta=False))
    assert voz.dicho == ("Estás en Roma, cerca de Pigna.", "es")
    assert respuesta.imagen_respuesta is None
    (linea,) = lineas_del_registro(tmp_path)
    assert (linea["donde"]["mapa"], linea["donde"]["error_mapa"]) == (None, "OSError: sin conexión")


def test_donde_sin_foto_la_pide(tmp_path):
    modelos = ModelosDonde(lambda foto: pytest.fail("sin foto no hay GeoCLIP"))
    respuesta, _ = pedir_donde(LUCIA, tmp_path, modelos, imagen=None)
    assert respuesta.texto == "Hazle una foto a lo que tienes delante y te digo dónde estás."
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["donde"] is None


def test_otra_funcionalidad_no_mira_donde_estoy(tmp_path):
    voz = Modelos("¿qué puedo comer aquí?", SEGURIDADES["carta"])
    atender("ejemplos/c1.wav", LUCIA, imagen=None, transcribir=voz.transcribir, puntuar=voz.puntuar,
            hablar=voz.hablar, ruta_registro=str(tmp_path / "registro.jsonl"),
            carpeta_salidas=str(tmp_path / "salidas"),
            modelos_donde=ModelosDonde(lambda foto: pytest.fail("no es dónde estoy")))
    assert lineas_del_registro(tmp_path)[0]["donde"] is None


MOVIL = [1.0, 0.0, 0.0]
CARTERA = [0.0, 1.0, 0.0]
LLAVES = [0.0, 0.0, 1.0]


@pytest.fixture
def fotos_bandeja(tmp_path):
    """Dos fotos de verdad, pequeñas, para que se puedan enderezar y marcar."""
    from PIL import Image

    rutas = {}
    for nombre in ["antes", "despues", "vacia"]:
        ruta = tmp_path / f"bandeja_{nombre}.jpg"
        Image.new("RGB", (200, 150), "white").save(ruta)
        rutas[nombre] = str(ruta)
    return rutas


def objetos_de_mentira(foto):
    """Lo que verían OWLv2, CLIP y DINOv2 en cada foto: antes hay móvil,
    cartera y llaves, y después falta la cartera."""
    if "antes" in foto:
        return [Objeto("a smartphone", (10, 10, 60, 60), MOVIL),
                Objeto("a leather wallet", (70, 10, 120, 60), CARTERA),
                Objeto("a bunch of keys", (130, 10, 180, 60), LLAVES)]
    if "despues" in foto:
        return [Objeto("a bunch of keys", (20, 80, 70, 130), LLAVES),
                Objeto("a smartphone", (100, 80, 150, 130), MOVIL)]
    return []


def pedir_control(perfil, tmp_path, imagen, audio="ejemplos/c12_bandeja.wav", frase="¿Está todo en la bandeja?"):
    voz = Modelos(frase, SEGURIDADES["control"])
    respuesta = atender(
        audio, perfil, imagen=imagen,
        transcribir=voz.transcribir, puntuar=voz.puntuar, hablar=voz.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"), carpeta_salidas=str(tmp_path / "salidas"),
        modelos_control=ModelosControl(objetos_de_mentira),
    )
    return respuesta, voz


def test_control_criterio_1_antes_nombra_guarda_y_marca(tmp_path, fotos_bandeja):
    respuesta, voz = pedir_control(LUCIA, tmp_path, fotos_bandeja["antes"])
    assert voz.dicho == ("Veo en tu bandeja el móvil, la cartera y las llaves.", "es")
    assert (tmp_path / "salidas" / "bandeja.json").is_file()
    assert respuesta.imagen_respuesta == str(tmp_path / "salidas" / "c12_bandeja_bandeja_antes.jpg")
    assert Path(respuesta.imagen_respuesta).is_file()


def test_control_criterio_4_despues_falta_la_cartera_y_se_borra_la_bandeja(tmp_path, fotos_bandeja):
    pedir_control(LUCIA, tmp_path, fotos_bandeja["antes"])
    respuesta, voz = pedir_control(LUCIA, tmp_path, fotos_bandeja["despues"], audio="ejemplos/c13_lo_tengo_todo.wav")
    assert voz.dicho == ("Te falta la cartera.", "es")
    assert not (tmp_path / "salidas" / "bandeja.json").exists()
    assert Path(respuesta.imagen_respuesta).is_file()


def test_control_criterio_10_en_ingles(tmp_path, fotos_bandeja):
    pedir_control(TOM, tmp_path, fotos_bandeja["antes"], frase="Check my tray")
    respuesta, voz = pedir_control(TOM, tmp_path, fotos_bandeja["despues"], frase="Have I got everything?")
    assert voz.dicho == ("You're missing your wallet.", "en")


def test_control_criterio_9_la_foto_no_vale_y_no_guarda_nada(tmp_path, fotos_bandeja):
    respuesta, _ = pedir_control(LUCIA, tmp_path, fotos_bandeja["vacia"])
    assert respuesta.texto == "No veo los objetos de la bandeja. Mírala otra vez."
    assert respuesta.imagen_respuesta is None
    assert not (tmp_path / "salidas" / "bandeja.json").exists()
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["control"]["foto_no_vale"] is True


def test_control_sin_foto_la_pide(tmp_path):
    modelos = ModelosControl(lambda foto: pytest.fail("sin foto no hay modelos"))
    voz = Modelos("¿Está todo en la bandeja?", SEGURIDADES["control"])
    respuesta = atender(
        "ejemplos/c12_bandeja.wav", LUCIA, imagen=None,
        transcribir=voz.transcribir, puntuar=voz.puntuar, hablar=voz.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"), carpeta_salidas=str(tmp_path / "salidas"),
        modelos_control=modelos,
    )
    assert respuesta.texto == "Mira la bandeja para que la vea."


def test_control_criterio_11_el_registro_lleva_cada_objeto_con_su_estado(tmp_path, fotos_bandeja):
    pedir_control(LUCIA, tmp_path, fotos_bandeja["antes"])
    pedir_control(LUCIA, tmp_path, fotos_bandeja["despues"])
    antes, despues = lineas_del_registro(tmp_path)
    assert antes["control"]["momento"] == "antes"
    assert despues["control"]["momento"] == "despues"
    estados = []
    for objeto in despues["control"]["objetos"]:
        estados.append((objeto["nombre"], objeto["parecido"], objeto["estado"]))
    assert estados == [("a smartphone", 1.0, "verde"), ("a leather wallet", 0.0, "rojo"), ("a bunch of keys", 1.0, "verde")]
    assert despues["control"]["de_mas"] == []
    assert despues["control"]["umbrales"] == {"esta": 0.45, "falta": 0.35}
    assert despues["carta"] is None and despues["donde"] is None


# ¿Dónde estoy? con vídeo

# El punto más probable de cada fotograma: tres en Roma y uno en Madrid.
FOTOGRAMAS = {"f1.jpg": (41.8986, 12.4769, 0.010), "f2.jpg": (41.9009, 12.4833, 0.012),
              "f3.jpg": (40.4168, -3.7038, 0.009), "f4.jpg": (41.8992, 12.4731, 0.008)}


def modelos_video(fotogramas=tuple(FOTOGRAMAS), puntos=FOTOGRAMAS, pedir_nombre=nominatim_de_roma):
    pintados = []

    def pintar(puntos_, salida):
        pintados.append(puntos_)
        Path(salida).write_bytes(b"png")
        return salida

    modelos = ModelosDonde(lambda foto: [puntos[foto]] + PANTEON[1:], pedir_nombre, pintar,
                           lambda video, carpeta: list(fotogramas))
    return modelos, pintados


def test_video_que_coincide_dice_el_sitio_del_centro(tmp_path):
    modelos, pintados = modelos_video()
    respuesta, voz = pedir_donde(LUCIA, tmp_path, modelos, imagen="ejemplos/plaza.mp4")
    assert respuesta.texto == "Estás en Roma, cerca de Pigna."
    assert respuesta.imagen_respuesta == str(tmp_path / "salidas" / "c10_donde_estoy_plaza.png")
    # un punto por fotograma en el mapa, el centro primero
    (puntos,) = pintados
    assert puntos[0] == FOTOGRAMAS["f2.jpg"] and len(puntos) == 4


def test_video_que_no_coincide_duda(tmp_path):
    lejos = dict(FOTOGRAMAS, **{"f1.jpg": (48.85, 2.35, 0.004), "f4.jpg": (50.94, 6.96, 0.004)})
    modelos, _ = modelos_video(puntos=lejos, pedir_nombre=lambda *a: pytest.fail("no se pide nombre si duda"))
    respuesta, _ = pedir_donde(LUCIA, tmp_path, modelos, imagen="ejemplos/plaza.mp4")
    assert respuesta.texto.startswith("No estoy seguro de dónde estás.")


def test_video_de_un_fotograma_se_lee_como_una_foto(tmp_path):
    modelos, pintados = modelos_video(fotogramas=["f1.jpg"])
    respuesta, _ = pedir_donde(LUCIA, tmp_path, modelos, imagen="ejemplos/plaza.mp4")
    assert respuesta.texto == "Estás en Roma, cerca de Pigna."
    assert len(pintados[0]) == 3  # los 3 puntos de la foto
    (linea,) = lineas_del_registro(tmp_path)
    assert "3 puntos" in linea["donde"]["motivo"]


def test_video_que_no_se_puede_leer_pide_una_foto(tmp_path):
    modelos, pintados = modelos_video(fotogramas=[])
    respuesta, voz = pedir_donde(TOM, tmp_path, modelos, imagen="ejemplos/plaza.mp4", frase="Where am I?")
    assert voz.dicho[0].startswith("I couldn't see the video.")
    assert respuesta.imagen_respuesta is None and pintados == []
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["donde"]["video"] == {"fotogramas": [], "coinciden": None}


def test_el_registro_del_video_guarda_fotogramas_centro_y_cuantos_coinciden(tmp_path):
    modelos, _ = modelos_video()
    pedir_donde(LUCIA, tmp_path, modelos, imagen="ejemplos/plaza.mp4")
    (linea,) = lineas_del_registro(tmp_path)
    bloque = linea["donde"]
    assert bloque["video"] == {"fotogramas": list(FOTOGRAMAS), "coinciden": 3, "centro": "f2.jpg"}
    assert len(bloque["puntos"]) == 4
    assert bloque["motivo"] == "3 de 4 fotogramas caen a 25 km o menos del centro"


def test_con_foto_el_registro_no_tiene_video(tmp_path):
    pedir_donde(LUCIA, tmp_path)
    (linea,) = lineas_del_registro(tmp_path)
    assert linea["donde"]["video"] is None


# La imagen del plato. Primero se lee la carta romana, que deja la pregunta
# pendiente, y después el viajero dice un número.

class Dibujante:
    """SD 3.5 Medium de mentira: apunta la frase y devuelve una imagen en blanco."""

    def __init__(self, fallar=False):
        self.frases = []
        self.fallar = fallar

    def dibujar(self, frase):
        from PIL import Image

        if self.fallar:
            raise RuntimeError("CUDA out of memory")
        self.frases.append(frase)
        return Image.new("RGB", (512, 512), "white"), {"carga_s": 58.6, "dibujo_s": 15.1}


def pedir_plato(frase, perfil, tmp_path, dibujante, caso="ninguna", imagen=None):
    voz = Modelos(frase, SEGURIDADES[caso])
    respuesta = atender(
        "ejemplos/numero.wav", perfil, imagen=imagen,
        transcribir=voz.transcribir, puntuar=voz.puntuar, hablar=voz.hablar,
        ruta_registro=str(tmp_path / "registro.jsonl"), carpeta_salidas=str(tmp_path / "salidas"),
        modelos_donde=modelos_donde(), modelos_plato=ModelosPlato(dibujante.dibujar),
    )
    return respuesta, lineas_del_registro(tmp_path)[-1]


def test_plato_criterio_2_dibuja_el_que_digo(tmp_path, foto_carta):
    pedir_carta(TOM, tmp_path, foto_carta)
    dibujante = Dibujante()
    respuesta, entrada = pedir_plato("El 2.", LUCIA, tmp_path, dibujante)
    assert respuesta.eleccion == "carta"
    assert dibujante.frases == ["Carbonara, guanciale, uovo, pecorino. "
                                "Food photography of the dish served on a plate in a restaurant."]
    assert respuesta.texto == ("Así suele ser Carbonara. Es una imagen orientativa: lo que lleva lo dice la carta. "
                               "Si quieres ver otro, dime su número.")
    assert respuesta.imagen_respuesta == str(tmp_path / "salidas" / "numero_plato_2.png")
    assert Path(respuesta.imagen_respuesta).is_file()
    # La pregunta sigue pendiente para poder ver otro.
    assert leer_pendiente(str(tmp_path / "salidas")) is not None


def test_plato_criterio_3_un_numero_que_no_esta(tmp_path, foto_carta):
    pedir_carta(TOM, tmp_path, foto_carta)
    dibujante = Dibujante()
    respuesta, entrada = pedir_plato("El 9.", LUCIA, tmp_path, dibujante)
    assert respuesta.texto == "No hay ningún plato con el número 9. Dime uno del 1 al 2."
    assert dibujante.frases == []
    assert entrada["plato"]["error"] == "no hay ningún plato verde con ese número"


def test_plato_criterio_4_un_numero_sin_carta_antes(tmp_path):
    dibujante = Dibujante()
    respuesta, entrada = pedir_plato("El 2.", LUCIA, tmp_path, dibujante)
    assert respuesta.eleccion == "ninguna"
    assert dibujante.frases == []
    assert entrada["plato"] is None


def test_plato_criterio_6_otra_peticion_borra_la_pregunta(tmp_path, foto_carta):
    pedir_carta(LUCIA, tmp_path, foto_carta)
    respuesta, _ = pedir_plato("¿Dónde estoy?", LUCIA, tmp_path, Dibujante(), caso="donde", imagen="ejemplos/panteon.jpg")
    assert respuesta.eleccion == "donde"
    assert leer_pendiente(str(tmp_path / "salidas")) is None


def test_plato_un_numero_con_el_control_va_al_control(tmp_path, foto_carta):
    pedir_carta(LUCIA, tmp_path, foto_carta)
    dibujante = Dibujante()
    respuesta, _ = pedir_plato("Tengo 2 móviles en la bandeja", LUCIA, tmp_path, dibujante, caso="control")
    assert respuesta.eleccion == "control"
    assert dibujante.frases == []


def test_plato_criterio_7_tom_en_ingles(tmp_path, foto_carta):
    pedir_carta(TOM, tmp_path, foto_carta)
    respuesta, _ = pedir_plato("The second one.", TOM, tmp_path, Dibujante())
    assert respuesta.texto == ("This is what Carbonara usually looks like. It's only an illustration: "
                               "the menu says what's in it. If you want to see another one, tell me its number.")


def test_plato_criterio_9_si_falla_lo_dice_y_lo_apunta(tmp_path, foto_carta):
    pedir_carta(TOM, tmp_path, foto_carta)
    respuesta, entrada = pedir_plato("El 1.", LUCIA, tmp_path, Dibujante(fallar=True))
    assert respuesta.texto == "No he podido dibujar el plato. Pregúntale al camarero cómo es."
    assert respuesta.imagen_respuesta is None
    assert entrada["plato"]["error"] == "RuntimeError: CUDA out of memory"


def test_plato_criterio_10_registro(tmp_path, foto_carta):
    pedir_carta(TOM, tmp_path, foto_carta)
    _, entrada = pedir_plato("El 1.", LUCIA, tmp_path, Dibujante())
    assert entrada["motivo"] == "el viajero pidió ver el plato 1 de la carta anterior"
    assert entrada["plato"] == {
        "numero": 1, "modelo": "stabilityai/stable-diffusion-3.5-medium", "nombre": "Cacio e pepe",
        "frase": "Cacio e pepe, pecorino, pepe nero. Food photography of the dish served on a plate in a restaurant.",
        "tiempos": {"carga_s": 58.6, "dibujo_s": 15.1},
        "imagen": str(tmp_path / "salidas" / "numero_plato_1.png"), "error": None,
    }
