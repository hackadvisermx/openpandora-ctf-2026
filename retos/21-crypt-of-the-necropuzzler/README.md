# 21 — crypt-of-the-necropuzzler

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 43  

## Objetivo

Resolver el rompecabezas de cuadrícula 7×7 en `crypt-of-the-necropuzzler.py` para derivar el hash SHA-512 que descifra la flag.

## Solución

Cada componente conexo (de `0`s o de `1`s) debe contener exactamente `0` o `2` celdas de cada etiqueta no nula (`1`, `2`, `3`), respetando las celdas fijas `f`. Mediante backtracking con poda por componentes cerrados/abiertos se obtiene la única asignación válida de `g` y se descifra la flag.

## Resultado

`lactf{i_may_or_may_not_have_blatantly_stolen_a_taiji_puzzle_lol}`
