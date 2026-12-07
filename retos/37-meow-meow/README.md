# 37 — meow meow

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 67  

## Objetivo

Encontrar la entrada de 35 caracteres aceptada por el autómata de estados en `meow` y `data.zip` (`data1`..`data7`).

## Solución

`meow` mapea los 29 caracteres (`a-z`, `_`, `{`, `}`) a índices `0..28` y divide la entrada en 7 bloques de 5 caracteres. Para cada bloque `i` (`1..7`), recorre 5 transiciones en `data{i}` (nodos de 29 `int32_t`, `0x74` bytes) desde el estado `0` exigiendo llegar al estado `0x63617400` (`"cat\0"`). Recorriendo hacia atrás 5 pasos desde `0x63617400` hasta `0` en cada `data{i}` dentro de `data.zip` se recupera un único bloque por archivo.

## Resultado

`lactf{meow_you_found_me_epcsihnxos}`
