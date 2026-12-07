# 38 — puzzlepalooza

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 68  

## Objetivo

Resolver el verificador de Sudoku 9×9 codificado en el binario ELF `puzzlepalooza` y recuperar la flag de 54 caracteres.

## Análisis paso a paso

1. **Lectura y codificación de 6 bits:**
   En `main` (`0x10e0`), el binario lee una línea de entrada, elimina el salto de línea y exige `strlen == 0x36` (`54` caracteres). Cada carácter $c$ debe cumplir $c - \text{0x40} \le \text{0x3f}$ (es decir, estar en el rango `[0x40, 0x7f]`).
   Los 6 bits bajos `(c - 0x40)` de los 54 caracteres se empaquetan en flujo LSB-first (`54 × 6 = 324` bits, `0x144`) y se aplican con XOR sobre un búfer inicial de 41 bytes cargado desde `.rodata`:
   - `0x20e0..0x20f0` (16 bytes en `buf[0..15]`)
   - `0x20f0..0x2100` (16 bytes en `buf[16..31]`)
   - `0x2100..0x2110` (16 bytes escritos en `buf[25..40]`, solapando los bytes `25..31`)

2. **Interpretación como tablero de Sudoku 9×9:**
   Los 41 bytes resultantes contienen 81 nibbles de 4 bits (del índice `0` al `80`), cada uno restringido al rango `0..8`. Estos 81 valores representan un tablero de Sudoku 9×9 con dígitos `0..8`.

3. **Pistas fijas y validación:**
   Entre `0x1257` y `0x1293`, el programa construye un arreglo de 46 bytes (`0x2e` bytes = 23 pares `(índice, valor)`) usando datos de `.rodata` (`0x20c0`, `0x20d0`, `0x2110`) e inmediatos (`0x024e044b`, `0x074f`), y verifica que las 23 celdas coincidan. Después comprueba las restricciones de filas, columnas y subcuadrículas 3×3.

4. **Inversión:**
   Resolviendo el Sudoku único a partir de las 23 pistas, empaquetando los 81 nibbles en 41 bytes, aplicando XOR con el búfer inicial de `.rodata` y extrayendo los 54 bloques de 6 bits (`+ 0x40`) se obtiene la flag.

## Procedimiento reproducible

1. Inspeccionar el binario y su sección `.rodata`:

```bash
file puzzlepalooza
objdump -d puzzlepalooza | sed -n '/<main>:/,/retq/p'
```

2. Ejecutar el siguiente script en Python para extraer el búfer inicial y las 23 pistas de `puzzlepalooza`, resolver el Sudoku e invertir el empaquetado de 6 bits:

```python
#!/usr/bin/env python3
import struct

with open("puzzlepalooza", "rb") as f:
    data = f.read()

buf_init = bytearray(41)
buf_init[0:16] = data[0x20E0:0x20F0]
buf_init[16:32] = data[0x20F0:0x2100]
buf_init[25:41] = data[0x2100:0x2110]

clues_raw = (
    data[0x20C0:0x20D0]
    + data[0x20D0:0x20E0]
    + data[0x2110:0x2118]
    + struct.pack("<I", 0x024E044B)
    + struct.pack("<H", 0x074F)
)
clues = [(clues_raw[i], clues_raw[i + 1]) for i in range(0, 46, 2)]

grid = [[None] * 9 for _ in range(9)]
rows = [set(range(9)) for _ in range(9)]
cols = [set(range(9)) for _ in range(9)]
boxes = [set(range(9)) for _ in range(9)]

for idx, val in clues:
    r, c = divmod(idx, 9)
    grid[r][c] = val
    rows[r].remove(val)
    cols[c].remove(val)
    boxes[(r // 3) * 3 + c // 3].remove(val)

empties = [(r, c) for r in range(9) for c in range(9) if grid[r][c] is None]

def solve(k: int = 0) -> bool:
    if k == len(empties):
        return True
    r, c = empties[k]
    b = (r // 3) * 3 + c // 3
    for v in sorted(rows[r] & cols[c] & boxes[b]):
        grid[r][c] = v
        rows[r].remove(v)
        cols[c].remove(v)
        boxes[b].remove(v)
        if solve(k + 1):
            return True
        rows[r].add(v)
        cols[c].add(v)
        boxes[b].add(v)
        grid[r][c] = None
    return False

assert solve()

nibbles = [grid[i // 9][i % 9] for i in range(81)]
target = bytearray(41)
for i, nib in enumerate(nibbles):
    target[i // 2] |= nib << ((i & 1) * 4)

xored = bytes(a ^ b for a, b in zip(buf_init, target))
bits = int.from_bytes(xored, "little")
flag = "".join(chr(((bits >> (6 * i)) & 0x3F) + 0x40) for i in range(54))
print(flag)
```

## Resultado

`HVM{solving_all_these_puzzles_without_looking_at_them}`

## Lecciones aprendidas

- En el desensamblado, los desplazamientos solapados en pila (`movaps` en `0x40(%rsp)` seguido de `movups` en `0x49(%rsp)`) corresponden a una inicialización de búfer optimizada por el compilador que hay que reproducir fielmente al extraer los bytes de `.rodata`.
- El empaquetado de caracteres ASCII en 6 bits (`c - 0x40`) permite codificar cadenas de texto imprimibles (`@`, `A-Z`, `_`, `a-z`, `{`, `}`) dentro de una estructura de datos compacta como un tablero de Sudoku de 81 nibbles.
