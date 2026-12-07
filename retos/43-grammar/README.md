# 43 — grammar

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 73  

## Objetivo

Reconstruir la cadena derivada por la gramática en `grammar-notes.txt` y el árbol coloreado `tree.png`.

## Solución

A partir de las profundidades de cada subárbol en `tree.png` (`AB BBCCB`):
- Rojo (`B`) alcanza profundidad 6 → símbolo no terminal `c` (`con`..`con5`), produciendo `t`, `p`, `r`, `f`.
- Morado (`C`) alcanza profundidad 2 → `d` (`dig`), produciendo `0` en ambas ocurrencias (`pr00f`).
- Naranja (`A`) tiene dos hijos → `cd` (`con2`, `dig`), produciendo `g0` + `t` = `g0t`.

## Resultado

`HVM{g0t_pr00f}`
