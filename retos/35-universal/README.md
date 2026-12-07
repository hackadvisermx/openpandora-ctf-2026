# 35 — universal

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 64  

## Objetivo

Recuperar la flag validada por `FlagChecker.class`.

## Solución

Al desensamblar con `javap -c -p`, `main` exige una entrada UTF-8 de 38 bytes y verifica 44 restricciones de la forma `((b[i] ^ (b[j] * 7)) ^ (~b[k] + 13)) & 255 == target`. Resolviendo el sistema bit a bit de LSB a MSB sobre $\mathbb{F}_2$ (rango completo 38 en cada bit) se obtiene la única solución.

## Resultado

`lactf{1_d0nt_see_3_b1ll10n_s0lv3s_y3t}`
