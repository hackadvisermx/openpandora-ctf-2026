# 52 — The Night Log

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 109  

## Objetivo

Extraer el mensaje oculto en las entradas generadas por el servicio `night-audit` dentro de `night_log.txt`.

## Análisis paso a paso

1. **Inspección del registro `night_log.txt`:** El archivo contiene 4,226 líneas de eventos de sistema con distintos servicios y niveles de severidad.
2. **Identificación del patrón acróstico:** Al filtrar las líneas correspondientes a `night-audit WARN`, aparecen exactamente 26 entradas numeradas secuencialmente desde `entry 1000` hasta `entry 1025`:
   ```text
   2026-12-04 00:10:09 night-audit WARN Hote entry 1000 initialised
   2026-12-04 00:11:47 night-audit WARN Verify entry 1001 initialised
   2026-12-04 00:13:18 night-audit WARN Mheck entry 1002 initialised
   2026-12-04 00:15:17 night-audit WARN {udit entry 1003 initialised
   ...
   ```
3. **Reconstrucción de la flag:** La primera letra de la palabra inmediatamente posterior a `night-audit WARN` (`H`, `V`, `M`, `{`, ...) presenta alteraciones ortográficas intencionadas (`Hote`, `Mheck`, `{udit`, `neview`, `1can`, `gount`, ...). Tomando el primer carácter de cada una de esas 26 palabras en el orden de `entry 1000..1025` se obtiene directamente la flag.

## Procedimiento reproducible

Con `grep` y `awk` en shell:

```bash
grep "night-audit WARN" night_log.txt | awk '{printf "%s", substr($5, 1, 1)} END {print ""}'
```

O mediante Python ordenando explícitamente por el número de entrada:

```python
import re

entries = []
pattern = re.compile(r"night-audit WARN (\S+) entry (\d+) initialised")

with open("night_log.txt", "r", encoding="utf-8") as f:
    for line in f:
        match = pattern.search(line)
        if match:
            word, entry_id = match.group(1), int(match.group(2))
            entries.append((entry_id, word[0]))

flag = "".join(ch for _, ch in sorted(entries))
print("Flag:", flag)
```

## Resultado

`HVM{n1ght_sh1ft_t3lls_4ll}`

## Lecciones aprendidas

- En análisis forense de registros, las anomalías léxicas (palabras mal escritas o símbolos fuera de lugar en mensajes repetitivos) suelen delatar canales esteganográficos basados en acrósticos.
- Vincular la extracción al identificador secuencial (`entry 1000..1025`) garantiza el orden correcto incluso si el registro hubiera sufrido reordenamientos.
