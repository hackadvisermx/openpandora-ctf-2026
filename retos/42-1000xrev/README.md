# 42 — 1000xREV

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 72  

## Objetivo

Analizar el binario ELF `1000xREV` y recuperar la flag sin esperar los `sleep(1)` por bit.

## Solución

`1000xREV` descodifica en `.rodata` los nombres `ns1.rev.openpandora.tech` (`15.235.50.63`), `len.rev.openpandora.tech` (longitud `34`) y `%d.rev.openpandora.tech`. Recorre una lista enlazada de 272 registros TXT (`<next>;<bit_idx>,<expected_bit>`) comparando bit a bit (MSB-first) con `sleep(1)` entre consultas. Consultando directamente los 272 registros TXT en `15.235.50.63:53` se reconstruye la flag completa.

## Resultado

`HVM{0n3_byt3_4t_4_t1m3_1000_t1m3s}`
