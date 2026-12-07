# 12 — too-loud-to-yap

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 29  

## Objetivo

Descifrar `ct.txt`, generado con una variante de cifrado Vigenère autokey interrumpida por palabras en mayúsculas.

## Solución

Cada vez que aparece una palabra en mayúsculas (`LACTF`, `HERES`, `THING`, `THERE`, `MOVIEA`, `STOPS`, `THCISA`, `OUTED`, `WHATS`, `QUITE`, `ATTHE`), la clave autokey de longitud 5 se reinicia a `AAAAA` (desplazamiento 0 para los siguientes 5 caracteres) y continúa usando el texto plano descifrado.

## Resultado

`lactf{down_with_cis_bus}`
