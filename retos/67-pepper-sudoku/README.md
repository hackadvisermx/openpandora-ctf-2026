# 67 — pepper-sudoku

**Categoría:** misc  
**Puntos:** 150  
**ID CTFd:** 97  

## Objetivo

Completar el Sudoku 9×9 en `c04_pepper_grid_event_open_01.json` y derivar la clave SHA-256 para descifrar la flag.

## Solución

Cada fila tenía exactamente un dígito faltante (`[8, 4, 9, 6, 2, 8, 9, 3, 6]`). Al unir los 81 dígitos por filas separados por comas, calcular su SHA-256 y aplicar XOR con `ciphertext_hex` se obtiene la flag.

## Resultado

`HVM{70a84400e98df55067751d74}`
