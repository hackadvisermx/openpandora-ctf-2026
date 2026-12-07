# 32 — ctfd-plus

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 61  

## Objetivo

Recuperar la flag validada por el binario ELF `ctfd_plus`.

## Solución

`main` compara cada uno de los 47 caracteres de entrada contra el byte devuelto por la función `0x1230` aplicada a los 47 enteros de 32 bits en `.data` (`0x4060`, offset `0x3060`). La función `0x1230` ejecuta 32 rondas de multiplicación modular, rotación derecha (`ror32`), suma y XOR, y suma los 4 bytes resultantes módulo 256. Reimplementando `0x1230` en Python se obtiene directamente la flag.

## Resultado

`lactf{m4yb3_th3r3_1s_s0m3_m3r1t_t0_us1ng_4_db}`
