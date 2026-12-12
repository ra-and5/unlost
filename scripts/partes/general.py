"""Lo del cuaderno de entrega que no es de ninguna parte: la portada, el resumen
y los dos anexos generales."""

from partes.comun import ancla

PORTADA = (
    "# Unlost\n\n"
    "*Never lost in translation.* Asistente de viaje para gafas de realidad aumentada. Escucha lo que pide "
    "el viajero, mira lo que ven las gafas y le contesta en voz, en su idioma.\n\n"
    "Lo usan Lucía y Tom. Unlost hace tres cosas. Lee una carta y dice qué puede pedir cada uno, dice dónde "
    "estás a partir de una foto y, en el control del aeropuerto, comprueba que no te dejas nada en la "
    "bandeja. Si no está seguro, lo dice y pregunta.\n\n"
    "**Cómo leerlo.** La parte principal enseña cada pieza con pocos ejemplos, los problemas que tuvimos y "
    "cómo los resolvimos. Cada una enlaza con su anexo, donde están el resto de ejemplos, los modelos que "
    "probamos y los límites con sus números.\n\n"
    "Se genera con `scripts/exportar_notebook.py` desde el repositorio y no se edita a mano. Hay que "
    "ejecutarlo con GPU (T4).\n\n"
)

RESUMEN = (
    ancla("resumen") + "## En resumen\n\n"
    "En las tres funcionalidades el modelo mira y el código decide, con reglas y umbrales que se pueden "
    "explicar.\n\n"
    "| Parte | Lo que hace el modelo | Lo que decide el código |\n"
    "|---|---|---|\n"
    "| La base | Whisper pasa la voz a texto y Qwen2.5-1.5B puntúa cada opción | Elige si la seguridad llega a 0,7 y, si no, pregunta |\n"
    "| La carta | Qwen3-VL-4B copia los platos de la foto en JSON | Traduce los alérgenos con el Reglamento (UE) 1169/2011 y pinta los colores |\n"
    "| ¿Dónde estoy? | GeoCLIP da los 3 puntos más probables y Nominatim pone nombre al primero | Duda si los puntos se separan más de 25 km |\n"
    "| El control | OWLv2 dice dónde hay objetos, CLIP qué es cada uno y DINOv2 si es el mismo | Verde desde 0,45 de parecido, rojo por debajo de 0,35 y gris en medio |\n\n"
    "Lo que dice Unlost son frases fijas que escribimos nosotros, en español y en inglés. La única línea que "
    "viene del modelo es «típico de…» en la carta. Cada petición deja en `registro.jsonl` lo que oyó, lo "
    "que eligió, con qué seguridad, qué modelos usó y por qué contestó lo que contestó."
)

ANEXO_T4 = (
    ancla("anexo-e") + "## Anexo E. La T4, memoria y tiempos\n\n[↩ volver al índice](#indice)\n\n"
    "Lo medido en Colab con una T4 de 15 GB.\n\n"
    "| Qué | Medida | Cuándo |\n"
    "|---|---|---|\n"
    "| La carta, ¿dónde estoy? y el control en la misma sesión | Cabe, sin errores | 09/12 |\n"
    "| Qwen3-VL-4B en float16 | Unos 9 GB de los 15. Se carga solo al pedir la carta y se libera al acabar | 09/12 |\n"
    "| Cargar Qwen3-VL-4B | 108 s la primera vez y unos 31 s las demás | 09/12 |\n"
    "| Leer una carta | De 46 s (la preparada) a 6 min 34 s (Rione 13, cortada en 55 platos). El cartel del metro, 3 s | 09/12 |\n"
    "| Cargar Qwen2.5 para comparar | 1,5B en 7 s, 3B en 108 s y 7B en 4 bits en 406 s | 07/12 |\n\n"
    "La T4 no tiene bfloat16, por eso Qwen3-VL va en float16. Descartamos cargarlo en 4 bits porque añade "
    "bitsandbytes y no hacía falta por memoria."
)

ANEXO_TRABAJO = (
    ancla("anexo-f") + "## Anexo F. Cómo trabajamos\n\n[↩ volver al índice](#indice)\n\n"
    "- **Una historia con criterios por funcionalidad.** Antes de programar, qué ve, qué oye, qué decide y "
    "qué contesta Unlost, con los casos en los que tiene que decir que no lo sabe.\n"
    "- **OpenSpec.** Cada cambio tiene su propuesta, su diseño con los supuestos, sus requisitos con "
    "escenarios y sus tareas (`openspec/`). Una tarea, un test y un commit.\n"
    "- **Tests con modelos de mentira.** Las reglas se prueban en el portátil sin cargar ningún modelo "
    "(`tests/`), y los modelos de verdad, en Colab con fotos y audios nuestros.\n"
    "- **Un cuaderno por parte.** Para probar una pieza sin cargar las demás, `cuadernos/` tiene un cuaderno "
    "de la base, la carta, ¿dónde estoy? y el control. Este cuaderno y esos salen del mismo código.\n"
    "- **Registro de cada petición.** `registro.jsonl` guarda por qué Unlost contestó lo que contestó, y las "
    "decisiones con sus pruebas están en `docs/decisiones.md`.\n"
    "- **Cada funcionalidad en su rama**, revisada por el otro antes de unirla."
)


def indice(piezas: list) -> str:
    partes = [("preparacion", "Preparación"), ("codigo", "El código")] + [(p.ANCLA, p.TITULO) for p in piezas] + [("resumen", "En resumen")]
    lineas = [f"{n}. [{titulo}](#{destino})" for n, (destino, titulo) in enumerate(partes, start=1)]
    anexos = [f"[{p.ANEXO}. {p.TITULO} a fondo](#anexo-{p.ANEXO.lower()})" for p in piezas]
    anexos += ["[E. La T4, memoria y tiempos](#anexo-e)", "[F. Cómo trabajamos](#anexo-f)"]
    return ancla("indice") + "### Índice\n\n" + "\n".join(lineas) + "\n\n**Anexos.** " + " · ".join(anexos)
