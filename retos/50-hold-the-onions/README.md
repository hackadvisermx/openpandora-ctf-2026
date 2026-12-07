# 50 — hold-the-onions

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 95  

## Objetivo

Filtrar los pedidos VIP válidos en `c02_pos_tickets_event_open_01.json` y decodificar los `grill_code`.

## Solución

Aplicando las reglas (`has_onions == False`, `cheese` auténtico y verificación de `crc16_hqx` con `binascii.crc_hqx(..., 0xFFFF)`), se obtienen 29 tickets ordenados por `line_seq` (`1..29`). Cada carácter se decodifica con `grill_code ^ sha256(f"VIP-GRILL-{line_seq}-{cheese}").digest()[0]`.

## Resultado

`HVM{daff6951da278e89415085f9}`
