# 38 — puzzlepalooza

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 68  

## Objetivo

Resolver el verificador de Sudoku 9×9 codificado en `puzzlepalooza`.

## Solución

`puzzlepalooza` toma 54 caracteres en `[0x40, 0x7f]`, empaqueta los 6 bits `(c - 0x40)` (324 bits) y los aplica con XOR sobre un búfer de 41 bytes de `.rodata`. El resultado se interpreta como 81 nibbles (`0..8`) de un Sudoku 9×9 con 23 pistas fijas. Resolviendo el Sudoku único, aplicando XOR con el búfer inicial y desempaquetando los bloques de 6 bits se recupera la flag.

## Resultado

`HVM{solving_all_these_puzzles_without_looking_at_them}`
