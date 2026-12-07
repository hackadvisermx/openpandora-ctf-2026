# 63 — McFlagChecker

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 57  

## Objetivo

Invertir el verificador implementado como datapack de Minecraft 1.20.4 en `chall.zip`.

## Solución

`check_flag.mcfunction` procesa los 40 caracteres de entrada en tres etapas invertibles antes de comparar contra 40 constantes:
1. XOR con un LCG (`(s * 97 + 129) % 256`, semilla `106`).
2. Exponenciación modular `6^x mod 251` (`f5`).
3. Multiplicación por una matriz `40x40` módulo `251` (`f6`, almacenada en NBT).

Resolviendo el sistema lineal mod 251 por eliminación gaussiana, calculando el logaritmo discreto base 6 mod 251 y aplicando el XOR del LCG se recupera la flag.

## Resultado

`lactf{y4Y_th1s_fl4g_g1v3s_y0u_4_d14m0nd}`
