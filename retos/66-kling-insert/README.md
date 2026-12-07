# 66 — Kling Insert

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 90  

## Objetivo

Predecir los siguientes valores del generador LCG (`m = 2147483647`) en `insert_log.txt` para descifrar el payload hexadecimal.

## Solución

A partir de los 6 primeros valores `x[0..5]`, se calculan el multiplicador `a = 1537615554` y el incremento `c = 1634880300` módulo $2^{31}-1$. Continuando la secuencia 30 pasos desde `x[5]` y aplicando XOR con `frame & 0xff` sobre cada byte del ciphertext se recupera la flag.

## Resultado

`HVM{n3xt_fr4m3_1s_pr3d1ct4bl3}`
