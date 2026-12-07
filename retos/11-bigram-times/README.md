# 11 — bigram-times

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 28  

## Objetivo

Invertir el cifrado por bigramas en `chall.py` sobre el alfabeto de 68 caracteres (módulo primo 67) para `lmmuu8e0GRtbEstbGDb{RGQ59cfE8HKO`.

## Solución

Al haber solo $68^2 = 4624$ bigramas posibles, se precalculan todas las preimágenes de cada bigrama cifrado, se descartan las dadas en `not_the_flag` y se selecciona la combinación legible que comienza con `HVM{`.

## Resultado

`HVM{tw0_by_tw0_th3_b1gr4ms_f4ll}`
