# 48 — small-pieces

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 93  

## Objetivo

Reconstruir la extracción fragmentada registrada en `access.log`.

## Solución

De las 2,400 líneas de `access.log`, 6 peticiones de `185.28.23.187` (`curl/8.5.0`) apuntan a `/api/export?part=<0..5>&d=<chunk>`. Ordenando los fragmentos `d` por `part` (`0..5`) y decodificando en Base64 se obtiene la flag.

## Resultado

`HVM{th3_w4tch_c4ught_1t_4t_9_02}`
