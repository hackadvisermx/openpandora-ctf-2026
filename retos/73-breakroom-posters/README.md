# 73 — breakroom-posters

**Categoría:** forensics  
**Puntos:** 200  
**ID CTFd:** 99  

## Objetivo

Extraer el flujo de bits oculto en los LSB del canal azul de `c06_breakroom_posters_event_open_01.png` (`64x64`).

## Solución

Los bits ocultos se encuentran en los LSB del canal azul en coordenadas pares `(y, x)` dentro de `y in range(8, 30, 2)` y `x in range(8, 56, 2)`. En orden MSB-first, los primeros 16 bits indican longitud `232` bits (29 bytes) seguidos de la flag ASCII.

## Resultado

`HVM{f225643ec46c48da036d1174}`
