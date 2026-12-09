# Design

## Context

Ver proposal.md, «Why». Hoy `ver_carta` en `asistente.py` hace todo esto.
- Lee la foto con EasyOCR (`lectura_carta.leer_texto`) y junta las líneas en renglones y en platos, por número o por posición.
- Lee en cada plato las frases, las notas generales y la leyenda (`frases_carta.py`).
- Pinta con `carta.pintar` y escribe la voz con `carta.recomendacion`, y Qwen2.5-1.5B solo dice qué platos son típicos.

`carta.py` decide el color con `Plato.dice` (restricción → apto, no apto o no dice), y eso no cambia. Lo que cambia es quién rellena `Plato.dice`, `Plato.precio` y `Plato.caja`.

Lo que probó el autor en local el 09/12 con Qwen3-VL-4B-Instruct en Rione 13: 56 platos y todos los precios bien. Los alérgenos salieron bien en 36 de 49 platos. Los fallos fueron «4pz» leído como alérgeno, La gialla sin el 8 y Napoli sin el 14.

## Goals / Non-Goals

**Goals:**
- Que cada criterio tenga su test con un modelo de mentira que devuelve un JSON fijo, sin GPU ni descargas.
- Que el código de la carta quede más corto que ahora. `frases_carta.py` (308 líneas) desaparece. `lectura_carta.py` pasa de 187 a 209 líneas, porque ahora hace también lo que hacían la tabla de frases y la leyenda. Entre `carta.py`, `lectura_carta.py` y `ver_carta` la carta baja de unas 810 a unas 530 líneas.
- Que en una T4 quepan a la vez Whisper, Qwen2.5-1.5B y el modelo de visión durante una petición de la carta.

**Non-Goals:**
- Cambiar `color_del_plato`, `preguntas_camarero`, el cambio de moneda o el orden de la recomendación.
- Leer los alérgenos escritos con palabras o cualquier leyenda.

## Decisions

1. **`lectura_carta.py` se reescribe y conserva el nombre.** Sigue haciendo lo mismo, pasar de la foto a platos, ahora con Qwen3-VL. Tendrá:
   - `INSTRUCCIONES`, el prompt;
   - `ALERGENOS_REGLAMENTO`, la tabla del 1 al 14;
   - `NUMERO_DE_ALERGIA`, que pasa de la alergia del perfil a su número (gluten 1, frutos secos 8);
   - `numeros_del_reglamento(escrito)` y `leer_alergenos(plato, escrito, perfil)` (no `numeros_de_alergenos`, que ya existe en `frases_carta.py` y chocaría en el cuaderno hasta que ese archivo se quite);
   - `caja_en_pixeles(caja, ancho, alto)`;
   - `platos_de_la_respuesta(datos, perfil, ancho, alto)`, que da los platos, el idioma, la moneda y el motivo si la foto no vale;
   - `leer_con_qwen_vl(foto)`, el modelo.

   La tabla `MONEDAS` y `json_de` ya existen y se reutilizan. `IDIOMAS_FRASES` pasa a `carta.py` como `IDIOMAS_CARTA`, al lado de `PREGUNTAS_CAMARERO`, porque ya no hay frases. `Plato.texto`, que juntaba las líneas del OCR, desaparece. Se descarta un archivo nuevo `vision_carta.py`, porque dejaría `lectura_carta.py` vacío o con dos formas de leer la carta.

2. **Un solo JSON con todo, y el código decide.** El prompt pide esto y nada más.

   ```
   {"idioma": "it", "moneda": "€",
    "platos": [{"nombre": ..., "precio": 12.5, "alergenos": "1, 7",
                "descripcion": ..., "vegetariano": "sí|no|no dice",
                "ingrediente": "guanciale", "bbox_2d": [x0, y0, x1, y1]}]}
   ```

   Las instrucciones del prompt son estas.
   - Copiar los alérgenos tal como están escritos, sin traducirlos ni mirar la leyenda.
   - Repetir el precio de la sección en cada plato.
   - Dar `ingrediente` solo si `vegetariano` es «no».
   - Poner `bbox_2d` en la escala de 0 a 1000 con la que Qwen3-VL da las cajas.

   El prompt pide `idioma` y `moneda` antes de `platos`, para que lleguen aunque la respuesta se corte.

   Se descarta pedir los alérgenos ya traducidos («gluten») porque se fía del modelo para la salud, y en Rione 13 la leyenda no se leía bien. También se descartan varias llamadas, una por plato o una para cajas y otra para el resto, porque cuestan más tiempo y más código para nada.

3. **Los alérgenos, con la tabla fija del reglamento.** `numeros_del_reglamento("4pz, 3, 7")` corta por todo lo que no sea letra o cifra y devuelve `({3, 7}, ["4pz"])`. Solo cuenta un trozo que sea un número entero del 1 al 14.

   Luego, por cada alergia del perfil:
   - si hay al menos un número válido y el de la alergia está, `NO_APTO`;
   - si hay al menos un número válido y el de la alergia no está, `APTO`;
   - si no hay ningún número válido, `NO_DICE`.

   La cita es lo escrito y la entrada de la tabla («1, 7 · 1 gluten»), para que el motivo y el registro se expliquen solos. Una alergia del perfil que no está en `NUMERO_DE_ALERGIA` queda siempre en `NO_DICE`.

4. **La dieta, del modelo con su ingrediente.**
   - **«sí».** `APTO`, con la cita «vegetariano según Qwen3-VL» (supuesto 4).
   - **«no».** Se comprueba que el ingrediente aparece en el nombre o en la descripción del plato, sin mayúsculas ni acentos. Si aparece, `NO_APTO` con el ingrediente como cita. Si no aparece, `NO_DICE`, y el registro apunta que no estaba.
   - **«no dice», ausente o algo raro.** `NO_DICE`.

   Solo se aplica si la dieta del perfil es vegetariana (supuesto 5).

5. **Las cajas.** `bbox_2d` va de 0 a 1000 sobre la foto. `caja_en_pixeles` la multiplica por el ancho y el alto entre 1000. Si no son 4 números, o si `x1 <= x0` o `y1 <= y0`, la caja queda en `None`, y `marcar` ya salta los platos sin caja. Si una caja se sale un poco de la foto, se recorta a sus bordes.

6. **Cargar, leer y liberar en cada petición de la carta.** `leer_con_qwen_vl(foto)` hace lo siguiente.
   - Importa `AutoModelForImageTextToText` y `AutoProcessor` dentro de la función, como Whisper y GeoCLIP. Es la forma que funcionó en la prueba en local del 09/12 con la librería real (transformers 5.27). Sin `torchvision` no arranca.
   - Carga el modelo con `dtype=torch.float16` y `device_map="cuda"`, y pasa la foto como imagen PIL en RGB dentro del mensaje, con `apply_chat_template(tokenize=True, return_dict=True)`.
   - Genera sin muestreo y con `max_new_tokens=MAXIMO_TOKENS_CARTA`. Rione 13, con 56 platos y sus cajas, necesita unos 5.000 tokens (supuesto 3).
   - En un `finally` hace `del modelo, procesador`, `gc.collect()` y `torch.cuda.empty_cache()`.

   No se guarda entre peticiones, a diferencia de EasyOCR y Qwen2.5. En fp16 son unos 9 GB de los 15 de la T4, y la carta es la única petición que lo usa. Cargarlo cada vez cuesta tiempo, unos 30 s desde el disco de Colab tras la primera descarga, pero las otras funcionalidades no se quedan sin memoria. Se descarta bfloat16 porque la T4 no lo tiene, y 4 bits porque añade bitsandbytes y no hace falta en memoria.

7. **La respuesta cortada.** Si la generación llega a `MAXIMO_TOKENS_CARTA`, el JSON se queda abierto y `json_de` falla. Entonces no se tira la carta. Se buscan `idioma` y `moneda` en el texto y, desde la `[` de `platos`, se leen uno a uno los platos con `json.JSONDecoder().raw_decode` hasta el primero que no esté completo. El registro apunta `respuesta_cortada: true` y cuántos platos llegaron. Así se conservan los platos que el modelo ya escribió enteros, y el que se cortó no se pinta a medias.

8. **La foto que no vale.** No vale si la llamada falla, si la respuesta no es JSON con una lista `platos`, o si ningún plato tiene precio. El motivo va al registro, y la voz pide otra foto como ahora. El cartel del metro tiene que dar una lista vacía. Si el modelo se inventa platos con precio, falla el criterio 9, y eso se mira en Colab (tarea manual).

9. **El aviso del camarero lo añade `ver_carta`.** `FRASES` gana `"camarero"` («Confírmalo con el camarero antes de pedir.» y «Check with the waiter before you order.»), y `ver_carta` lo pone al final de todo texto que no sea `no_vale`. `recomendacion` no cambia, y sus tests tampoco.

10. **El registro de la carta.** Se quitan `metodo_platos` y `leyenda` y se añade `modelo_carta: "Qwen3-VL-4B-Instruct"`. Cada plato gana estos campos.
   - `alergenos_escritos`, lo que copió el modelo.
   - `alergenos`, los números que contó.
   - `ignorados`.
   - `vegetariano`, con su `ingrediente` y si `ingrediente_en_el_plato`.
   - `caja`, en píxeles o `None`.

   Se guardan también la respuesta cruda del modelo cuando no es JSON (cortada a 500 caracteres) y el tiempo de carga y de lectura, para la defensa.

11. **La carta preparada, hecha con un script.** `scripts/hacer_carta_preparada.py` la dibuja con Pillow, con el mismo aspecto que la de ahora. Tiene los mismos 7 platos y precios, una línea de descripción y su lista de números. Al pie lleva la leyenda del reglamento en italiano en lugar de la nota «tranne il n. 7».

    | Plato | Precio | Descripción | Alérgenos | Lucía | Tom |
    |---|---|---|---|---|---|
    | 1 Carciofi alla giudia | 9 € | carciofi fritti, vegetariano | 9 | 🟢 | 🟢 |
    | 2 Tonnarelli cacio e pepe | 12 € | pasta senza glutine, pecorino, pepe, vegetariano | 7 | 🟢 | 🟢 |
    | 3 Tagliatelle ai funghi | 14 € | funghi porcini, vegetariano | (ninguno) | ⚪ | ⚪ |
    | 4 Bucatini all'amatriciana | 13 € | guanciale, pecorino, pomodoro | 1, 3, 7 | 🔴 | 🟢 |
    | 5 Risotto ai carciofi | 18 € | carciofi, burro, vegetariano | 7, 9 | 🟡 | 🟡 |
    | 6 Abbacchio alla romana | 32 € | agnello al forno, patate | 12 | 🔴 | 🟡 |
    | 7 Tiramisù al pistacchio | 7 € | savoiardi, mascarpone, pistacchio | 1, 3, 7, 8 | 🔴 | 🔴 |

    Para Tom, 12 £ son unos 14,40 €, así que el 3 a 14 € no se pasa. Sale gris solo por no tener números. Para el test de los colores esperados se usa el JSON que se espera del modelo con esta carta, guardado en `tests/`. Lo que devuelva el modelo de verdad se comprueba en Colab.

12. **El cuaderno.**
    - `INSTALACION` cambia `easyocr` por `transformers>=4.57 torchvision`.
    - `ORDEN` quita `frases_carta`.
    - Se deja de generar `cuadernos/comparar_modelos.ipynb`, con `COMPARAR_MODELOS`, `construir_comparacion` y sus tests. Se hizo en la 2.1, porque sin `frases_carta.py` ese código ya no se podía importar. La comparación usa el OCR y la tabla de frases, que ya no existen. El `.ipynb` que ya está en el repo se queda tal cual, como constancia del código. No tiene salidas, y el resultado de la comparación está como texto en el cuaderno de entrega (`RESULTADO_COMPARACION`).
    - La celda que leía sin la tabla de frases también se quita. Los textos de lo que salió mal con Qwen2.5 se quedan, con una línea que dice que llevaron a la tabla de frases y que esta llevó a Qwen3-VL.
    - Los límites de las cartas reales se reescriben con lo de Rione 13 en local y con lo que salga en Colab.

## Risks / Trade-offs

- [En fp16, Qwen3-VL puede desbordarse y dar texto sin sentido] → La prueba en Colab (tarea manual) lo dirá. Si pasa, se prueba antes con `attn_implementation="sdpa"` y se avisa al autor antes de cambiar de precisión.
- [Una foto grande da miles de tokens de imagen y no cabe en la T4] → Las fotos de `ejemplos/` miden como mucho 1600×2133. Si no cabe, se limita `max_pixels` en el procesador (supuesto 6).
- [El modelo se salta un número o lee uno que no es (La gialla sin el 8)] → Es el límite que queda, y el aviso del camarero va siempre. Un número que falta da `APTO` en falso. Por eso el criterio 5 deja gris el plato sin números, pero un plato con una lista incompleta no se puede detectar.
- [El modelo dice «sí» vegetariano a un plato con carne] → No se puede comprobar en el texto. Queda como límite en el cuaderno y el aviso del camarero va siempre.
- [Una carta con un orden de alérgenos distinto al del reglamento] → Se trata como el reglamento. Queda como límite en el cuaderno.
- [Cargar el modelo en cada petición de la carta tarda] → Con las cartas de la demo son 6 cargas. Se mide en Colab y se apunta en el registro.
- [Choca con `f2-donde` en `asistente.py` y en `exportar_notebook.py`] → La última tarea trae `main` cuando el PR #5 esté unido, y los conflictos se resuelven ahí.

## Migration Plan

Va en la rama `carta-qwen-vl` desde `main`. Al unirla, el código de EasyOCR y de la tabla de frases desaparece, pero queda en el historial y en los cambios archivados `f1-carta`, `f1-frases-carta` y `f1-leyenda-alergenos`. Para volver atrás basta revertir el PR.

## Supuestos para revisar

1. El modelo es `Qwen/Qwen3-VL-4B-Instruct`, el mismo que se probó en local, sin cuantizar.
2. Si una carta cambia el orden del reglamento, sale mal y queda como límite. No se lee la leyenda en ningún caso.
3. `MAXIMO_TOKENS_CARTA = 6000`. En local, el 4B escribió unos 3.000 tokens con Rione 13 sin cajas ni vegetariano, así que con los dos campos nuevos cabe. Si una carta lo pasa, se queda con los platos completos (decisión 7). Confirmado por el autor el 09/12.
4. Si el modelo dice que un plato es vegetariano, se acepta sin comprobar nada en el texto. Solo se comprueba el «no». Es el error peligroso, porque un «sí» falso haría que Lucía comiera carne, y no hay nada en el texto con qué comprobarlo. Se deja así y va a los límites conocidos del cuaderno (tarea 3.1). Confirmado por el autor el 09/12.
5. Solo se mira la dieta vegetariana, la de Lucía. Una dieta vegana en el perfil quedaría como «no dice», porque no está en la demo.
6. Las fotos se pasan enteras, sin reducirlas, salvo que no quepan en la T4.
7. «frutos secos» es solo el 8 (frutos de cáscara). El 5, cacahuetes, no cuenta para Tom.
8. Un plato cuyos alérgenos son solo cosas que no valen («4pz») cuenta como sin alérgenos escritos, así que sale gris.
9. Se deja de generar el cuaderno de comparación de modelos, y el que hay se queda tal cual.
