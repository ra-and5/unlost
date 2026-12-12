# Proposal

## Why

Antes de montar el cuaderno final se pule cada cuaderno por partes, empezando por la base. Cada ejemplo volcaba la línea entera de `registro.jsonl` y tapaba lo importante, el límite de la maleta salía antes que los ejemplos y no se medía nada con las métricas de la asignatura. La Unidad 6 da dos para el ASR, el WER y la latencia, y los pasos de un asistente de voz, que es lo que es Unlost.

## What Changes

- Cada ejemplo enseña una tarjeta: lo que oye Whisper (con su WER si se sabe la frase), la seguridad de cada opción con una barra, lo que elige con ✓ o ✗, la respuesta y cuánto tarda cada paso. El JSON del registro ya no sale en cada ejemplo, y `ver_registro()` lo enseña entero cuando hace falta. Vale para los cuatro cuadernos, porque la función es común.
- `registro.jsonl` guarda cuánto tarda cada paso: oír, entender, hacer y hablar.
- La parte principal de la base lleva una celda «Lo visto en la asignatura» con los pasos del asistente de voz de la Unidad 6, y «Where am I?» en lugar de «¿Dónde estoy?», porque duda y pregunta. El límite de la maleta pasa a los límites, después de los ejemplos.
- El anexo A termina con un registro completo, cómo llegamos al clasificador de ahora (las vueltas con sus números) y las medidas de los 15 audios: WER, latencia y matriz de confusión.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `notebook-entrega`: la tarjeta en lugar del registro en cada ejemplo, y las medidas de la base.
- `registro-peticiones`: el tiempo de cada paso, en un requisito nuevo.

## Fuera de alcance

- Probar el `initial_prompt` de Whisper, salvo que el WER saque errores de oído.
- Un clasificador mayor (Qwen2.5-3B) para la maleta. Queda como límite.
- El cuaderno final y los enlaces de Colab (`#scrollTo`), que van cuando estén pulidos los cuatro.

## Impact

`unlost/asistente.py` (tiempos), `scripts/partes/comun.py` (la tarjeta y las medidas), `scripts/partes/base.py`, los tests de esas piezas y los cuadernos regenerados.
