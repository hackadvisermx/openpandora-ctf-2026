# 01 — Blind Paste

**Categoría:** misc  
**Puntos:** 50  
**ID CTFd:** 1  
**URL:** https://ctf.openpandora.tech/challenges  

## Objetivo

Desenvolver el token entregado en el archivo personal del equipo (`blind-paste.zip`) que fue codificado tres veces en el camino.

## Observaciones

Al descargar `/hvm/handout/blind-paste` se obtiene `blind-paste.zip` con un único archivo `token.txt`:

```text
R1E0REtOUlVNUTNXRU5SU0dNWVRHTkJXR0kzRENNWlJHWVlUR05SVEdJWlRLTVpWR01ZREdPSldHVTNESU1aUkdNNERHTlJUR0VaVFNNWlhHWVlUTU1SVEdJM1dJPT09
```

La terminación `PT09` corresponde a `===` en Base64, lo que sugiere capas sucesivas de codificación.

## Solución

Desenvolviendo las tres capas en orden inverso (**Base64 -> Base32 -> Hex**):

```python
import base64

s = open("token.txt").read().strip()
s1 = base64.b64decode(s)
s2 = base64.b32decode(s1)
flag = bytes.fromhex(s2.decode()).decode()
print(flag)
```

Salida:
1. Base64 decode: `GQ4DKNRUMQ3WENRSGMYTGNBWGI3DCMZRGYYTGNRTGIZTKMZVGMYDGOJWGU3DIMZRGM4DGNRTGEZTSMZXGYYTMMRTGI3WI===`
2. Base32 decode: `48564d7b6231346261316136323535303965643138363139376162327d`
3. Hex decode: `HVM{b14ba1a625509ed186197ab2}`

## Verificación

- [x] Descargar `blind-paste.zip` con la sesión autenticada.
- [x] Decodificar las tres capas (Base64, Base32, Hex).
- [x] Enviar la flag a `/api/v1/challenges/attempt`: respuesta `Correct`.
- [x] Fecha de verificación: 2026-12-06.

## Resultado

`HVM{b14ba1a625509ed186197ab2}`
