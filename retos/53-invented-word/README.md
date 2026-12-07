# 53 — invented-word

**Categoría:** forensics  
**Puntos:** 150  
**ID CTFd:** 5  

## Objetivo

Recuperar el mensaje oculto en `clip_032.wav` (`invented-no.zip`).

## Solución

Extrayendo el bit menos significativo (LSB) de cada muestra PCM de 16 bits en orden MSB-first se obtiene un prefijo de longitud big-endian (`0x001d` = 29) seguido de la flag de 29 bytes.

## Resultado

`HVM{52a615c4fec2550807ef1033}`
