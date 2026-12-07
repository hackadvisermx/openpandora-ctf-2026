# 30 — extended

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 53  

## Objetivo

Invertir la codificación de `gen.py` aplicada sobre `chall.txt`.

## Solución

`gen.py` convierte cada carácter ASCII de 8 bits reemplazando el primer `'0'` por `'1'` (lo que equivale a activar el bit más significativo, `b | 0x80`) y escribe los bytes en `iso8859-1`. Aplicando `b & 0x7f` a cada byte de `chall.txt` se recupera la flag original.

## Resultado

`lactf{Funnily_Enough_This_Looks_Different_On_Mac_And_Windows}`
