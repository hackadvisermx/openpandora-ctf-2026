# 18 — purged-messages

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 39  

## Objetivo

Reconstruir el mensaje borrado en `#general` a partir de `mod-log-export.txt` ignorando otros canales.

## Solución

Concatenando en orden las 6 piezas purgadas de `#general` (`SFZNe3d` + `oNHRfdG` + `gzX20wZ` + `HNfdDAw` + `a180dzR` + `5fQ==`) y decodificando en Base64 se obtiene la flag.

## Resultado

`HVM{wh4t_th3_m0ds_t00k_4w4y}`
