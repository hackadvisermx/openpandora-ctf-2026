# 17 — CATS!

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 37  

## Objetivo

Encontrar el nombre del lugar guardado por la cámara en `CATS.jpeg`.

## Solución

Al inspeccionar los metadatos EXIF con `exiftool`, el campo `User Comment` contiene una cadena en Base64:

```text
User Comment : SFZNe24xbjNfbDF2M3NfbjBfczNjcjN0c30=
```

Al decodificarla en Base64 se obtiene la flag.

## Resultado

`HVM{n1n3_l1v3s_n0_s3cr3ts}`
