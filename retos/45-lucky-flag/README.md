# 45 — lucky-flag

**Categoría:** web  
**Puntos:** 100  
**ID CTFd:** 86  

## Objetivo

Recuperar la flag oculta en la aplicación web `http://ctf.openpandora.tech:18084/`.

## Solución

`main.js` selecciona un botón aleatorio entre 10,000 elementos `.box` y le asigna una cadena codificada con XOR `0x62`. Al decodificarla en Python (`chr(ord(c) ^ 0x62)`) se obtiene directamente la flag.

## Resultado

`HVM{lucky_sl0ts_p4y_0ut}`
