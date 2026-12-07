# 05 — Audited Blend

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 10  
**Archivo(s):** `audited-blend.zip` (`submission.csv`)

## Objetivo

Identificar las filas anómalas dentro del archivo `submission.csv` y reconstruir el mensaje oculto en sus valores numéricos.

## Análisis paso a paso

1. **Inspección del formato CSV:** `submission.csv` contiene 1200 registros con columnas `id` y `prediction`. En condiciones normales, la columna `prediction` presenta exactamente 6 dígitos decimales.
2. **Detección de anomalías de precisión:** al verificar la longitud de la parte decimal (`prediction.split(".")[-1]`), 1171 filas tienen 6 decimales, mientras que exactamente **29 filas** presentan **7 decimales**.
3. **Extracción y ordenamiento:** al ordenar esas 29 filas anómalas por `id` ascendente y tomar los últimos 3 dígitos de `prediction` como enteros decimales (`int(p[-3:])`), todos los valores corresponden a códigos ASCII imprimibles (`072`, `086`, `077`, `123`, ...) que forman la flag completa.

## Procedimiento reproducible

Descomprimir el paquete y ejecutar el script en Python:

```bash
unzip -o audited-blend.zip
python3 - <<'EOF'
import csv

with open("submission.csv", "r", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print(f"Total de filas: {len(rows)}")

anomalies = sorted(
    (int(r["id"]), r["prediction"])
    for r in rows
    if len(r["prediction"].split(".")[-1]) != 6
)
print(f"Filas anómalas encontradas: {len(anomalies)}")

flag = "".join(chr(int(pred[-3:])) for _, pred in anomalies)
print("Flag:", flag)
EOF
```

## Resultado

`HVM{fed5e0fcb25b83dc54c6dda2}`

## Lecciones aprendidas

- En conjuntos de datos tabulares grandes, las desviaciones de formato (como dígitos decimales adicionales en valores de punto flotante) son indicadores directos de manipulación o esteganografía.
- Cuando los registros no están ordenados secuencialmente en el archivo, es fundamental ordenar por la clave primaria (`id`) antes de decodificar la carga útil.
