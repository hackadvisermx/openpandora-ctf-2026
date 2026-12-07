# 59 — big e

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 21  

## Objetivo

Recuperar el mensaje cifrado dos veces con el mismo módulo $n$ y exponentes coprimos $e_1, e_2$ en `chall.py`.

## Solución

Dado $\gcd(e_1, e_2) = 1$, mediante el algoritmo extendido de Euclides se hallan $a, b$ tales que $a e_1 + b e_2 = 1$, y se recupera $m \equiv c_1^a c_2^b \pmod n$.

## Resultado

`HVM{b1g_3_sm4ll_d_s3nd_h3lp}`
