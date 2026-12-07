# 72 — 24-static-gates

**Categoría:** crypto  
**Puntos:** 200  
**ID CTFd:** 96  

## Objetivo

Encontrar el camino de costo mínimo sobre aristas `PASS_VERIFIED` desde `v1.2.0_START` hasta `v1.2.24_LAUNCH` en `c03_gate_graph_event_open_01.json` y descifrar el ciphertext.

## Solución

Filtrando únicamente las aristas con `verdict == "PASS_VERIFIED"` y ejecutando Dijkstra, se obtiene el camino único de costo `48` a través de 24 aristas. Uniendo sus `seal_token` con `|`, calculando el SHA-256 y aplicando XOR con `ciphertext_hex` se recupera la flag.

## Resultado

`HVM{50eb3866047d1e0c444aa6a7}`
