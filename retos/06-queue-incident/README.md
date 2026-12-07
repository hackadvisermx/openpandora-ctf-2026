# 06 — queue-incident

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 11  

## Objetivo

Reconciliar `send_log.jsonl` y `broker_log.txt`, identificar la cola afectada por eventos `DISPUTE` y reportar la secuencia `ACK` del último trabajo válido previo al primer `DISPUTE`.

## Solución

En `broker_log.txt`, los únicos eventos `DISPUTE` pertenecen a la cola `dispatch` (`DI-4104` en `ts=2319` y `DI-4105` en `ts=2504`). El último `ACK` en `dispatch` antes de `ts=2319` tiene `seq=869732`.

## Resultado

`HVM{lch_dispatch_869732}`
