# 52 — The Night Log

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 109  

## Objetivo

Extraer el mensaje oculto en las líneas emitidas por `night-audit` en `night_log.txt`.

## Solución

Al filtrar las 26 líneas con `night-audit WARN` en orden de aparición (`entry 1000`..`1025`), la primera letra de la palabra siguiente forma directamente la flag (`Hote`, `Verify`, `Mheck`, `{udit`, ...).

## Resultado

`HVM{n1ght_sh1ft_t3lls_4ll}`
