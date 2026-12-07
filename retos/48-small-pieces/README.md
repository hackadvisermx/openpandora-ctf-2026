# 48 — small-pieces

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 93  

## Objetivo

Reconstruir la exfiltración fragmentada registrada en el archivo de registro HTTP `access.log`.

## Análisis paso a paso

1. **Filtrado de tráfico anómalo en `access.log`:** El archivo consta de 2,400 líneas en formato Combined Log. Al buscar peticiones hacia rutas de exportación o agentes automatizados, destacan 6 peticiones `GET` procedentes de la dirección IP `185.28.23.187` con `User-Agent` `curl/8.5.0` dirigidas al endpoint `/api/export`:
   - `part=3&d=aHRfMXRf` (`09:10:02`)
   - `part=5&d=Mn0` (`09:10:25`)
   - `part=0&d=SFZNe3Ro` (`09:22:38`)
   - `part=4&d=NHRfOV8w` (`09:41:34`)
   - `part=2&d=aF9jNHVn` (`09:44:54`)
   - `part=1&d=M193NHRj` (`10:18:24`)
2. **Reordenamiento cronológico/lógico:** Las peticiones no llegaron en el orden secuencial del mensaje original, sino etiquetadas con el parámetro `part` (`0` a `5`). Ordenando los fragmentos `d` por `part` ascendente se obtiene la cadena `SFZNe3RoM193NHRjaF9jNHVnaHRfMXRfNHRfOV8wMn0` (43 caracteres).
3. **Decodificación Base64 con relleno:** La longitud de la cadena concatenada es 43, por lo que requiere un carácter de relleno `=` para ser múltiplo de 4 antes de decodificar en Base64 estándar, revelando la flag en ASCII.

## Procedimiento reproducible

Filtrado rápido desde la terminal:

```bash
grep "185.28.23.187" access.log
```

Script completo en Python para extraer, ordenar, rellenar y decodificar los fragmentos:

```python
import base64
import re

parts = {}
pattern = re.compile(r'185\.28\.23\.187.*GET /api/export\?part=(\d+)&d=([^\s"]+)')

with open("access.log", "r", encoding="utf-8") as f:
    for line in f:
        match = pattern.search(line)
        if match:
            part_idx = int(match.group(1))
            parts[part_idx] = match.group(2)

b64_payload = "".join(parts[i] for i in sorted(parts))
b64_payload += "=" * (-len(b64_payload) % 4)
flag = base64.b64decode(b64_payload).decode("utf-8")
print("Flag:", flag)
```

## Resultado

`HVM{th3_w4tch_c4ught_1t_4t_9_02}`

## Lecciones aprendidas

- En registros de acceso extensos, agrupar por dirección IP, `User-Agent` o parámetros de consulta inusuales permite aislar canales de exfiltración fragmentada de bajo volumen.
- Cuando se concatenan fragmentos Base64 sin padding (`=`), es necesario normalizar la longitud a múltiplo de 4 antes de decodificar en modo estricto.
