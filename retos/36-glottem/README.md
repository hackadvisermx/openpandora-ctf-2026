# 36 — glottem

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 66  

## Objetivo

Recuperar la flag válida para el políglota `sh`/`node`/`python3` `glottem`.

## Solución

`glottem` ejecuta `node $0 "$flag" && python3 $0 "$flag"`:
- En Node.js calcula el hash polinomial `d = (d * 31 + s.charCodeAt(i)) % 93097` y exige `d == 61343`.
- En Python 3 suma `e[i-6][alpha.index(s[i])][alpha.index(s[i+1])]` para `i` en `range(6, len(s) - 2)` y exige `d == 260`.

La tabla `e` tiene 26 capas cuyos valores mínimos son `10`, por lo que `26 * 10 = 260` se alcanza únicamente tomando transiciones de peso `10` en todas las capas (longitud total 34 con `lactf{...}`). Mediante programación dinámica con diccionario inglés sobre `e` y filtrando por el hash `61343` se obtiene la frase única.

## Resultado

`lactf{solve_one_get_two_free_deal}`
