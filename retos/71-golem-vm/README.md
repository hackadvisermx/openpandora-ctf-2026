# 71 — Golem VM

**Categoría:** rev  
**Puntos:** 200  
**ID CTFd:** 89  

## Objetivo

Invertir el bytecode de la máquina virtual de pila en `golem.py`.

## Solución

Tras comprobar longitud `32` (`0x10 0x20`), el programa ejecuta 32 bloques independientes de 10 bytes, verificando `((key[idx] ^ c1) + c2) & 0xff == target` para cada índice `0..31`. Invirtiendo cada bloque (`((target - c2) & 0xff) ^ c1`) se recupera la flag.

## Resultado

`HVM{g0l3m_runs_wh4t_y0u_f33d_1t}`
