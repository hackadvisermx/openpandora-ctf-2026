# 05 — Audited Blend

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 10  

## Objetivo

Identificar las filas anómalas en `submission.csv` y reconstruir el mensaje oculto ordenándolas por `id`.

## Solución

De las 1200 filas del CSV, 1171 tienen exactamente 6 decimales en `prediction` y 29 tienen 7 decimales. Al ordenar esas 29 filas por `id` ascendente, los últimos 3 dígitos de cada predicción forman el código ASCII de la flag:

```python
import csv

rows = list(csv.DictReader(open("submission.csv")))
sloppy = sorted(
    (int(r["id"]), r["prediction"])
    for r in rows
    if len(r["prediction"].split(".")[-1]) != 6
)
print("".join(chr(int(p[-3:])) for _, p in sloppy))
```

## Resultado

`HVM{fed5e0fcb25b83dc54c6dda2}`
