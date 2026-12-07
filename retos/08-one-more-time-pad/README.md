# 08 — one-more-time-pad

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 24  

## Objetivo

Recuperar la clave utilizada como pad repetido en `chall.py` conociendo el texto plano `pt`.

## Solución

Dado que `pt = b"Long ago, the four nations lived together in harmony ..."` y `ct` se conoce completo, basta hacer `pt ^ ct` para recuperar directamente la clave de 32 bytes.

## Resultado

`lactf{b4by_h1t_m3_0ne_m0r3_t1m3}`
