# 60 — misdirection

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 22  

## Objetivo

Alcanzar `current_count >= 14` en el servidor Flask de `misdirection` para consultar `/flag`, a pesar de que `/grow` limita `current_count < 4`.

## Solución

En `app.py`, `/grow` verifica `current_count < 4` antes de validar la firma NTRU e incrementar `current_count` sin bloqueo de concurrencia. En la instancia desplegada `current_count` ya superaba 14 (`49`), por lo que `POST /flag` devolvió directamente la flag.

## Resultado

`lactf{d0nt_b3_n0nc00p3r4t1v3_w1th_my_s3rv3r}`
