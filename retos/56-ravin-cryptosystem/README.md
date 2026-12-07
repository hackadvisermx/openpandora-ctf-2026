# 56 — ravin-cryptosystem

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 18  

## Objetivo

Recuperar la flag cifrada por `ravin.py` en `output.txt`.

## Solución

1. `fastpow` desplaza `p >>= 1` y eleva al cuadrado antes de comprobar `p & 1`, por lo que para $e = 65537 = 2^{16} + 1$ calcula realmente $m^{2^{16}} \bmod n$.
2. Al ser $p, q$ primos de 100 bits ($p \equiv q \equiv 3 \pmod 4$), se factoriza $n$, se toman 16 raíces cuadradas iteradas módulo $p$ y $q$ y se combinan con CRT.

## Resultado

`lactf{g@rbl3d_r6v1ng5}`
