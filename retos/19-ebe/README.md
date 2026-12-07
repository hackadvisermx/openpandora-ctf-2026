# 19 — EBE

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 40  

## Objetivo

Recuperar la flag enviada por UDP en `EBE.pcap`, filtrando los bytes inyectados según la RFC 3514.

## Solución

La RFC 3514 define el *Evil Bit* (bit `0x8000` en el campo Flags/Fragment Offset de la cabecera IPv4). Al concatenar únicamente los payloads UDP de los paquetes IPv4 con el bit malicioso en `0` se obtiene la flag limpia.

## Resultado

`lactf{3V1L_817_3xf1l7R4710N_4_7H3_W1N_51D43c8000034d0c}`
