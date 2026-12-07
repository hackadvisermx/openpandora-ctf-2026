# 62 — endians

**Categoría:** misc  
**Puntos:** 150  
**ID CTFd:** 36  

## Objetivo

Invertir la recodificación UTF-16 de endianness cambiada en `chall.txt`.

## Solución

`gen.py` codifica el texto ASCII en `utf-16-be` y lo decodifica como `utf-16-le` (produciendo caracteres CJK). Invirtiendo la operación (`s.encode("utf-16-le").decode("utf-16-be")`) se recupera la flag.

## Resultado

`lactf{1_sur3_h0pe_th1s_d0es_n0t_g3t_l0st_1n_translati0n!}`
