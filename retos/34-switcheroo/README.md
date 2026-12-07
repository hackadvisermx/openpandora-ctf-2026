# 34 — switcheroo

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 63  

## Objetivo

Recuperar la flag verificada por el binario ELF `switcheroo`.

## Solución

`switcheroo` lee 64 bytes (63 caracteres + `\n`) e indexa en una tabla de 128 entradas de 64 bits en `.data` (`0x40203c`). Cada entrada codifica en sus bytes (rotados con `rol r8, 8`) el conteo de posiciones válidas y los índices `0..63` permitidos para ese carácter ASCII. Invirtiendo la tabla se reconstruye la flag única.

## Resultado

`HVM{sw1tch3d_4t_th3_l4st_s3c0nd_butn0b0dyw4s3v3rl00k1ngqu13tly}`
