# 24 — patricks-paraflag

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 47  

## Objetivo

Invertir la transformación aplicada a la entrada en el binario ELF `patricks-paraflag`.

## Solución

En `main`, el programa divide la cadena de entrada en dos mitades e intercala sus caracteres (`out[2*i] = in[i]`, `out[2*i+1] = in[len/2 + i]`) antes de comparar con `target = "l_alcotsft{_tihne__ifnlfaign_igtoyt}"`. Desintercalando (`target[::2] + target[1::2]`) se recupera la flag original.

## Resultado

`lactf{the_flag_got_lost_in_infinity}`
