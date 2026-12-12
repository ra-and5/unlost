# Design

## Contexto

`scripts/exportar_notebook.py` tiene 461 líneas y genera un solo cuaderno en el que todo va seguido: el código, los criterios, la carta, ¿dónde estoy?, el control y la prueba a ciegas. Los textos de la historia (`INTENTO_QWEN`, `LIMITES_CARTA`, `DONDE_LIMITES`…) están en el mismo archivo.

## Decisiones

1. **Una pieza por parte, con la misma forma.** Cada archivo de `scripts/partes/` (`base.py`, `carta.py`, `donde.py`, `control.py`) define `TITULO`, `ANCLA`, `PAQUETES` (lo que instala además de lo común), `archivos(raiz)` (los ejemplos que necesita), `principal(raiz)` y `a_fondo(raiz)` (listas de celdas). `comun.py` tiene lo que comparten: crear celdas, la instalación, la subida de ejemplos, `ver_ejemplo` y las celdas del código. Así una rama nueva (`donde-video`, `carta-plato`) solo toca su pieza y no se pisa con las demás.
2. **Todos los cuadernos llevan todo el código.** Los `.py` solo importan la biblioteca estándar al cargarse y los modelos se cargan la primera vez que se usan, así que definirlo todo cuesta segundos. `asistente.py` necesita los nombres de todas las piezas al definirse (`ModelosCarta` usa `leer_con_qwen_vl`). Lo que cambia entre cuadernos es lo que se instala, los ejemplos y las celdas que se ejecutan.
3. **La base se puede probar sin GPU.** Sus criterios y la prueba a ciegas no llevan foto, así que solo usan Whisper y Qwen2.5-1.5B. Su cuaderno no pide GPU.
4. **Subir solo lo que falta.** La celda comprueba los archivos de ese cuaderno, dice cuáles faltan y pide solo esos. Antes solo miraba si existía la carpeta, y con un archivo de menos salía el error confuso «rate must be specified».
5. **El control, por parejas.** Cada «después» compara con el «antes» anterior, así que la parte principal lleva la pareja sin las llaves y el anexo la pareja con todo. Cada pareja empieza borrando la bandeja guardada.
6. **Anclas HTML para los enlaces.** Cada parte y cada anexo empiezan con `<a id="..."></a>`. Los enlaces `[→ Anexo B](#anexo-b)` y `[↩ volver](#carta)` funcionan en Colab y en Jupyter sin depender de cómo cada uno numera los títulos.
7. **Los anexos, uno por parte, más dos generales.** A la base, B la carta, C ¿dónde estoy?, D el control, E la T4 (memoria y tiempos medidos) y F cómo trabajamos. Cambia las letras de la guía (que iban por tema), porque así cada anexo lo genera su pieza.

## Supuestos

1. Colab sigue los enlaces a `#id` de una etiqueta `<a id>` en markdown. Se comprueba en la tarea de Colab. Si no, se cambian por el nombre de la sección.
2. Con la parte principal más corta, el cuaderno final se ejecuta entero en la T4 como el del 09/12, porque carga los mismos modelos.

## Riesgos

- **Nikolas empieza `carta-plato` sobre el exportador viejo.** Se avisa en `docs/guia.md` §8 de que su parte del cuaderno va en `scripts/partes/carta.py` y que hasta que esto se una solo toque `unlost/`.
