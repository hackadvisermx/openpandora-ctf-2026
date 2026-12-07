# 33 — pbr

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 62  

## Objetivo

Recuperar la flag embebida en el shader SPIR-V del binario Rust/Vulkano `pbr`.

## Solución

1. En `pbr` (`0xa6338`..`0xb692c`) se encuentra un módulo SPIR-V con el shader `sea_frag`.
2. `sea_frag` transforma tres bloques `mat4` de 16 bytes (`b0`, `b1`, `b2`) durante 69 pasos (`~x & 0xff`, permutación 4×4 y `+1`), verificando las sumas esperadas en un arreglo de 210 enteros.
3. Invirtiendo las transformaciones (`251 - x` por byte y la permutación `p = [4, 1, 2, 11, 5, 12, 0, 13, 6, 14, 7, 9, 15, 3, 10, 8]`) sobre los tres bloques se reconstruye la flag completa.

## Resultado

`lactf{ru5t_vu1k4n_n_sp1rv_mak3_pr3tty_ba53d_r3v}`
