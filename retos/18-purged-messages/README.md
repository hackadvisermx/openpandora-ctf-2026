# 18 — purged-messages

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 39  

## Objetivo

Reconstruir el mensaje original eliminado en el canal `#general` a partir del registro de moderación `mod-log-export.txt`, descartando los fragmentos pertenecientes a otros canales.

## Análisis paso a paso

1. **Inspección de `mod-log-export.txt`:**
   El archivo contiene 21 líneas con acciones de moderación de *OpenPandora Arena*. Varias entradas corresponden a mensajes purgados (`message purged from #<canal> ... fragment kept for review: "..."`) acompañados de notas del moderador `@Ghost` que indican el orden de las piezas (`piece 1`, `piece 2`, ..., `piece 6`).

2. **Filtrado por canal (`#general`):**
   Existen fragmentos purgados de otros canales (`#announcements` y `#mod-chat`) que actúan como distractores:
   - `#announcements`: `"bmljZSB0c"`, `"9uZyBjaGF"`
   - `#mod-chat`: `"nkgLSB3cm"`
   
   Filtrando exclusivamente las entradas de `#general`, quedan exactamente 6 fragmentos en orden cronológico/secuencial:
   1. `SFZNe3d` (piece 1)
   2. `oNHRfdG` (piece 2)
   3. `gzX20wZ` (piece 3)
   4. `HNfdDAw` (piece 4)
   5. `a180dzR` (piece 5)
   6. `5fQ==` (piece 6)

3. **Reconstrucción y decodificación:**
   Al concatenar los 6 fragmentos se obtiene `SFZNe3doNHRfdGgzX20wZHNfdDAwa180dzR5fQ==`. Decodificando esta cadena Base64 se recupera la flag.

## Procedimiento reproducible

Script en Python para extraer, concatenar y decodificar automáticamente los fragmentos de `#general`:

```python
import base64
import re

with open("mod-log-export.txt", "r", encoding="utf-8") as f:
    content = f.read()

pieces = re.findall(
    r'message purged from #general .*?fragment kept for review: "([^"]+)"',
    content,
)
b64_payload = "".join(pieces)
flag = base64.b64decode(b64_payload).decode("utf-8")

print("Piezas (#general):", pieces)
print("Base64:", b64_payload)
print("Flag:", flag)
```

Ejecución:

```bash
python3 solve.py
```

## Resultado

`HVM{wh4t_th3_m0ds_t00k_4w4y}`

## Lecciones aprendidas

- En el análisis de registros (*logs*), el filtrado preciso por contexto (en este caso, el canal `#general`) evita la corrupción de datos por entradas de ruido o de otros canales.
- Los fragmentos Base64 divididos en bloques cortos pueden reconstruirse de forma determinista si se respeta el orden secuencial indicado en el registro.
