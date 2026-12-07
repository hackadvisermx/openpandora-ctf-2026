# 01 — Blind Paste

**Categoría:** misc  
**Puntos:** 50  
**ID CTFd:** 1  
**URL:** https://ctf.openpandora.tech/challenges  
**Archivo(s):** `blind-paste.zip` (`token.txt`)

## Objetivo

Recuperar la flag contenida en `token.txt` (dentro de `blind-paste.zip`), la cual fue sometida a tres capas sucesivas de codificación.

## Análisis paso a paso

1. **Inspección inicial del archivo:** al descomprimir `blind-paste.zip`, se obtiene `token.txt` con una cadena de 128 caracteres:
   ```text
   R1E0REtOUlVNUTNXRU5SU0dNWVRHTkJXR0kzRENNWlJHWVlUR05SVEdJWlRLTVpWR01ZREdPSldHVTNESU1aUkdNNERHTlJUR0VaVFNNWlhHWVlUTU1SVEdJM1dJPT09
   ```
2. **Detección de la primera capa (Base64):** el sufijo `PT09` corresponde a `===` al decodificarse desde Base64, lo que indica una codificación Base64 externa sobre otra cadena con relleno (`=`).
3. **Detección de la segunda capa (Base32):** tras decodificar Base64 se obtiene una cadena compuesta únicamente por letras mayúsculas `A-Z`, dígitos `2-7` y el relleno `===`:
   ```text
   GQ4DKNRUMQ3WENRSGMYTGNBWGI3DCMZRGYYTGNRTGIZTKMZVGMYDGOJWGU3DIMZRGM4DGNRTGEZTSMZXGYYTMMRTGI3WI===
   ```
   Este alfabeto corresponde exactamente a **Base32**.
4. **Detección de la tercera capa (Hexadecimal):** al decodificar Base32 se obtiene una cadena de 56 caracteres hexadecimales (`0-9`, `a-f`):
   ```text
   48564d7b6231346261316136323535303965643138363139376162327d
   ```
   Los primeros bytes `48 56 4d 7b` corresponden en ASCII a `HVM{`, confirmando que la capa interna es representación hexadecimal de la flag en UTF-8/ASCII.

## Procedimiento reproducible

Descomprimir el paquete y ejecutar el script de decodificación en orden inverso (**Base64 → Base32 → Hex**):

```bash
unzip -o blind-paste.zip
python3 - <<'EOF'
import base64

with open("token.txt", "r", encoding="utf-8") as f:
    raw = f.read().strip()

layer1 = base64.b64decode(raw)
print("Capa 1 (Base64 -> Base32):", layer1.decode())

layer2 = base64.b32decode(layer1)
print("Capa 2 (Base32 -> Hex):   ", layer2.decode())

flag = bytes.fromhex(layer2.decode()).decode("utf-8")
print("Capa 3 (Hex -> ASCII):    ", flag)
EOF
```

## Resultado

`HVM{b14ba1a625509ed186197ab2}`

## Lecciones aprendidas

- Las codificaciones encadenadas suelen dejar firmas estructurales reconocibles en sus alfabetos y caracteres de relleno (`=` en Base64/Base32, `PT09` como representación Base64 de `===`).
- Identificar la firma de cada capa de afuera hacia adentro permite automatizar la reversión de forma determinista sin recurrir a fuerza bruta.
