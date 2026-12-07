# 40 — shattered-memories

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 70  

## Objetivo

Reconstruir la flag fragmentada en el binario ELF `shattered-memories`.

## Solución

En `main`, el binario exige longitud 40 (`0x28`) y compara 5 bloques de 8 bytes mediante `strncmp` en orden desordenado:
- offset `0x00`: `HVM{glu3`
- offset `0x08`: `d_th3_m3`
- offset `0x10`: `m0r13s_b`
- offset `0x18`: `4ck_up_t`
- offset `0x20`: `0g3th3r}`

## Resultado

`HVM{glu3d_th3_m3m0r13s_b4ck_up_t0g3th3r}`
