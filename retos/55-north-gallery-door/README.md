# 55 — north-gallery-door

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 13  

## Objetivo

Encontrar la clave de 29 bytes validada por el binario ELF `door` (`door-v1225.zip`).

## Solución

`main` (`0x1209`) exige longitud `0x1d` (29) y compara `((0xc5 * i + 0x10) & 0xff) ^ input[i]` contra los 29 bytes en `.data` (`0x4020`). Invirtiendo el XOR se obtiene la clave exacta.

## Resultado

`HVM{97c9f87d15affa749713a8fe}`
