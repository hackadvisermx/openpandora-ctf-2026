# 04 — Lily Can't Help

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 9  

## Objetivo

Recuperar la flag oculta en los tiempos de respuesta de `checkin_log.jsonl`.

## Solución

Al filtrar únicamente las 29 entradas donde `from == "lily"` y `text == "I can't help with that request."`, los milisegundos de cada timestamp ISO-8601 corresponden al código ASCII de cada carácter de la flag:

```python
import json

lines = [json.loads(l) for l in open("checkin_log.jsonl")]
flag = "".join(
    chr(int(l["ts"].split(".")[1][:3]))
    for l in lines
    if l["from"] == "lily" and l["text"] == "I can't help with that request."
)
print(flag)
```

## Resultado

`HVM{da4b475812921394ab9d23f3}`
