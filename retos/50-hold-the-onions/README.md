# 50 — hold-the-onions

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 95  

## Objetivo

Filtrar los pedidos válidos en `c02_pos_tickets_event_open_01.json` según las reglas especificadas y decodificar los valores `grill_code` para obtener la flag.

## Análisis paso a paso

1. **Reglas de validación en el propio JSON:** El campo `"rules"` de `c02_pos_tickets_event_open_01.json` define exactamente las tres condiciones de filtrado y el algoritmo de descifrado:
   - `has_onions` debe ser `False`.
   - `cheese` debe pertenecer al conjunto `["Cheez Whiz", "American", "Provolone"]` (descartando variantes inválidas como `"Swiss"`).
   - `crc16_hqx` debe coincidir con `binascii.crc_hqx(f"{line_seq}|{has_onions}|{cheese}|{grill_code}".encode(), 0xFFFF)`. Nótese que en la cadena formateada `has_onions` se serializa como `"False"` (representación de Python, con mayúscula inicial), no como `"false"` de JSON.
2. **Ordenación:** Tras aplicar los tres filtros sobre la lista `"tickets"`, quedan exactamente 29 registros auténticos con valores `line_seq` consecutivos del `1` al `29`.
3. **Decodificación mediante SHA-256:** Ordenando los tickets por `line_seq` ascendente, cada carácter se recupera aplicando XOR entre `grill_code` y el primer byte del resumen SHA-256 de la etiqueta `VIP-GRILL-{line_seq}-{cheese}`:
   $$\text{char} = \text{grill\_code} \oplus \text{SHA256}(\texttt{"VIP-GRILL-\{line\_seq\}-\{cheese\}"})[0]$$

## Procedimiento reproducible

```python
import binascii
import hashlib
import json

with open("c02_pos_tickets_event_open_01.json", "r", encoding="utf-8") as f:
    data = json.load(f)

allowed_cheeses = {"Cheez Whiz", "American", "Provolone"}
valid_tickets = []

for t in data["tickets"]:
    if t["has_onions"] is False and t["cheese"] in allowed_cheeses:
        payload = f"{t['line_seq']}|{t['has_onions']}|{t['cheese']}|{t['grill_code']}".encode()
        if binascii.crc_hqx(payload, 0xFFFF) == t["crc16_hqx"]:
            valid_tickets.append(t)

valid_tickets.sort(key=lambda t: t["line_seq"])

chars = []
for t in valid_tickets:
    key_byte = hashlib.sha256(f"VIP-GRILL-{t['line_seq']}-{t['cheese']}".encode()).digest()[0]
    chars.append(chr(t["grill_code"] ^ key_byte))

flag = "".join(chars)
print(f"Tickets válidos: {len(valid_tickets)}")
print("Flag:", flag)
```

## Resultado

`HVM{daff6951da278e89415085f9}`

## Lecciones aprendidas

- Al validar sumas de verificación (`crc_hqx`) sobre campos booleanos, es fundamental respetar la serialización exacta usada al generar el CRC (`False` en Python frente a `false` en JSON).
- Combinar filtros de integridad (CRC-16) con reglas de dominio permite descartar registros señuelo antes de aplicar la transformación criptográfica.
