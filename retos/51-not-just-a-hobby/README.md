# 51 — not-just-a-hobby

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 108  

## Objetivo

Renderizar los píxeles iluminados por el módulo Verilog `v.v` para leer la flag dibujada.

## Solución

`v.v` recibe coordenadas de 7 bits (`x, y` en `0..127`) y contiene 15,745 términos `(x == ... && y == ...)`. Aplicando la semántica de 7 bits en Verilog (los literales `7'dN` se truncan módulo 128 y los literales enteros sin tamaño `>= 128` nunca coinciden con señales de 7 bits), se filtran los 4,801 pares válidos `(x, y)` y se renderizan a una imagen PNG donde aparece dibujada la flag.

## Resultado

`HVM{n0t_just4_h0bby}`
