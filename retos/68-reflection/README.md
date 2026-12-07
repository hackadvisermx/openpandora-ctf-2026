# 68 — reflection

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 106  

## Objetivo

Recuperar la flag validada por la expresión DWARF en `.eh_frame` del binario Rust `reflection`.

## Solución

1. `main` (`0x3050`) entra en `panic!` de inmediato; la lógica real reside en la entrada FDE `0x00005014` (`0x4db94`, longitud `0x3284`) de `.eh_frame`, que define una `DW_CFA_val_expression` de 12 KB para `rip`.
2. El bytecode DWARF referencia `(r8 >> shift) & 0xff`, de donde se recuperan los 23 bits bajos `r8 & 0x7fffff = 0x8578b` exigiendo rangos válidos de longitud de racha y desplazamientos contiguos (`8..45`).
3. El bytecode codifica un Nonograma sobre la matriz de bits `40x8` del cuerpo de la flag (38 pistas por fila y 8 pistas por columna). Resolviendo el Nonograma y verificando con una VM DWARF en Python se obtiene la flag.

## Resultado

`lactf{sike_this_is_actually_a_pumber_reference}`
