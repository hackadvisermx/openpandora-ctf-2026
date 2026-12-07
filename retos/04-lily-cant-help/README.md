# 04 — Lily Can't Help

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 9  
**Archivo(s):** `lily-cant-help.zip` (`checkin_log.jsonl`)

## Objetivo

Recuperar la flag oculta en los metadatos temporales del registro de conversaciones `checkin_log.jsonl`.

## Análisis paso a paso

1. **Inspección del registro JSON Lines:** `checkin_log.jsonl` contiene 41 objetos JSON (uno por línea), cada uno con campos como `ts` (timestamp ISO-8601 con milisegundos, por ejemplo `...T...072Z`), `from` y `text`.
2. **Detección de un patrón anómalo:** al revisar los mensajes, se observa un subconjunto repetitivo de 29 entradas idénticas donde `from == "lily"` y `text == "I can't help with that request."`. El número 29 coincide exactamente con la longitud estándar de las flags del evento (`HVM{` + 24 caracteres + `}`).
3. **Correlación con los milisegundos del timestamp:** al extraer la parte fraccionaria de 3 dígitos de `ts` (los milisegundos) para esas 29 entradas en orden secuencial, los valores numéricos caen en el rango ASCII imprimible (`072`, `086`, `077`, `123`, ...), que equivalen exactamente a `H`, `V`, `M`, `{`, etc.

## Procedimiento reproducible

Descomprimir el paquete y ejecutar el script en Python:

```bash
unzip -o lily-cant-help.zip
python3 - <<'EOF'
import json

with open("checkin_log.jsonl", "r", encoding="utf-8") as f:
    entries = [json.loads(line) for line in f if line.strip()]

print(f"Total de entradas en el log: {len(entries)}")

filtered = [
    e for e in entries
    if e.get("from") == "lily" and e.get("text") == "I can't help with that request."
]
print(f"Entradas filtradas: {len(filtered)}")

chars = [chr(int(e["ts"].split(".")[1][:3])) for e in filtered]
flag = "".join(chars)
print("Flag:", flag)
EOF
```

## Resultado

`HVM{da4b475812921394ab9d23f3}`

## Lecciones aprendidas

- En análisis forense de logs, los campos de alta precisión como los milisegundos o microsegundos de un timestamp pueden utilizarse como canal encubierto (covert channel) sin alterar el orden cronológico ni el contenido textual visible.
- Filtrar por mensajes de error repetitivos o plantillas constantes permite aislar rápidamente los registros portadores frente al tráfico normal.
