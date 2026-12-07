# 31 — caterpillar

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 60  

## Objetivo

Recuperar la flag verificada en `caterpillar.js`.

## Solución

`caterpillar.js` compara cada `flag.charCodeAt(i) == v` codificando los enteros `i` y `v` como cadenas unarias de `-~` sobre `[]` (en JavaScript, `-~x` equivale a `x + 1` y `[]` se convierte a `0`). Contando las repeticiones de `-~` en cada una de las 29 cláusulas se obtienen directamente los códigos ASCII de la flag.

## Resultado

`HVM{v3ry_hungry_st1ll_hungry}`
