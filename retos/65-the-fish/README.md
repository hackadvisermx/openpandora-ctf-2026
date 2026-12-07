# 65 — the-fish

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 59  

## Objetivo

Recuperar la flag validada por el programa `><>` (Fish) embebido en `fish.py`.

## Solución

El código `><>` empaqueta la entrada como entero big-endian $N$ y ejecuta la iteración de Collatz hasta $N = 1$, registrando en un acumulador binario $c$ (iniciado en `1`) la paridad de cada paso (`0` si $N$ par, `1` si $N$ impar) y comparando $c$ contra una constante de 754 dígitos. Invirtiendo la trayectoria de Collatz desde `1` según los bits de $c$ se recupera $N$ y su representación ASCII.

## Resultado

`lactf{7h3r3_m4y_83_50m3_155u35_w17h_7h15_1f_7h3_c011472_c0nj3c7ur3_15_d15pr0v3n}`
