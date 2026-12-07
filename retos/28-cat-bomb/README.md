# 28 — cat bomb!

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 51  

## Objetivo

Recuperar el mensaje oculto en los metadatos de `cat-bomb.jpeg`.

## Solución

Al inspeccionar con `exiftool`, la etiqueta `User Comment` contiene `SFZNe2IwMG1fZzAzc190aDNfazF0dHl9`, que al decodificarse en Base64 entrega la flag.

## Resultado

`HVM{b00m_g03s_th3_k1tty}`
