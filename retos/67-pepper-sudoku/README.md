# 67 — pepper-sudoku

**Categoría:** misc  
**Puntos:** 150  
**ID CTFd:** 97  

## Objetivo

Completar la cuadrícula Sudoku $9 \times 9$ en `c04_pepper_grid_event_open_01.json`, derivar la clave SHA-256 según las instrucciones del archivo y descifrar `ciphertext_hex`.

## Análisis paso a paso

1. El archivo JSON `c04_pepper_grid_event_open_01.json` contiene el campo `instructions`, una matriz `grid` de $9 \times 9$ (con `0` marcando las celdas vacías) y `ciphertext_hex` (30 bytes).
2. Al inspeccionar `grid`, cada una de las 9 filas tiene exactamente un `0`, por lo que el dígito faltante en cada fila queda determinado de forma única como $\{1, \dots, 9\} \setminus \text{fila}$:
   - Valores faltantes por fila: `[8, 4, 9, 6, 2, 8, 9, 3, 6]`.
3. Siguiendo las instrucciones (`Flatten all 81 solved digits row-major joined by commas (e.g. '4,1,9,...'), take SHA-256, and XOR repeating digest bytes with ciphertext_hex`), se concatena la matriz resuelta en orden por filas separada por comas (`"4,7,8,6,2,1,5,9,3,6,2,1,..."`).
4. Se calcula el resumen SHA-256 de esa cadena ASCII (32 bytes) y se aplica XOR byte a byte contra `ciphertext_hex` para obtener la flag.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
import hashlib
import json

with open("c04_pepper_grid_event_open_01.json", "r", encoding="utf-8") as f:
    data = json.load(f)

grid = data["grid"]
for r in range(9):
    missing = (set(range(1, 10)) - set(grid[r])).pop()
    for c in range(9):
        if grid[r][c] == 0:
            grid[r][c] = missing

flat = ",".join(str(x) for row in grid for x in row)
key = hashlib.sha256(flat.encode("ascii")).digest()
ct = bytes.fromhex(data["ciphertext_hex"])
flag = bytes(ct[i] ^ key[i % len(key)] for i in range(len(ct)))
print(flag.decode("ascii"))
EOF
```

## Resultado

`HVM{70a84400e98df55067751d74}`

## Lecciones aprendidas

- Antes de implementar un solver general (backtracking o SAT/SMT) para un rompecabezas, conviene verificar el grado de restricción de las instancias: en este caso cada fila tenía un único valor desconocido.
- Es fundamental respetar exactamente el formato de serialización especificado para la derivación de clave (orden row-major y comas sin espacios).
