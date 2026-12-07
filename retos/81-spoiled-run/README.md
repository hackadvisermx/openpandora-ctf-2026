# 81 — spoiled-run

- **Categoría:** `forensics`
- **Puntos:** `300`
- **ID CTFd:** `15`

## Objetivo

Correlacionar las evidencias operativas y de telemetría en `exhibits/` para determinar la causa real del incidente, el minuto exacto (`HHMM`) de la alarma y el identificador de muelle (`dock_id`), ensamblando la bandera con el formato `HVM{<cause_code>_<HHMM>_<dock_id>}`.

## Análisis paso a paso

1. **Identificación de la unidad afectada (`exhibits/claims_memo.txt`):**
   El memorando identifica la unidad afectada como `unit: U-5`. Aunque el conductor alega `wet_pallet`, tanto el `README.txt` como el propio memorando advierten que la versión del reclamo es un relato y no evidencia verificada.

2. **Determinación de la causa consistente (`exhibits/maintenance_record.txt` y `exhibits/sensor_reel_b.txt`):**
   `maintenance_record.txt` evalúa cuatro posibles causas y descarta tres (`dock_hold`, `late_seal`, `wet_pallet: EXCLUDED`), marcando únicamente:
   `cold_snap: CONSISTENT — signature present in the night's records`.
   Al cruzar `sensor_reel_b.txt` (temperatura del producto), se confirma una caída abrupta de `3.0 °C` entre `12:50` (`4.2 °C`) y `12:55` (`1.2 °C`), mientras que `sensor_reel_a.txt` (temperatura del aire) permanece estable entre `3.6 °C` y `4.4 °C`.

3. **Hora exacta de la alarma y muelle (`exhibits/telematics.txt` y `exhibits/dock_receipt.txt`):**
   En `telematics.txt`, el evento de alarma para `U-5` registra:
   `12:53 unit U-5 dock D-15 event=reefer_alarm`
   Esto coincide con la ventana `12:50`–`12:55` observada en el sensor del producto y fija `<HHMM>` = `1253` y `<dock_id>` = `D-15`, corroborado por `dock_receipt.txt` (`dock D-15 unit U-5 bay A`).

## Procedimiento reproducible

1. Ejecutar el siguiente script desde el directorio que contiene `exhibits/`:

```python
import re
from pathlib import Path

exhibits = Path("exhibits")

# 1. Identificar la unidad afectada en claims_memo.txt
claims = (exhibits / "claims_memo.txt").read_text()
unit_match = re.search(r"^unit:\s*(\S+)", claims, re.MULTILINE)
assert unit_match, "Unit not found in claims_memo.txt"
unit = unit_match.group(1)

# 2. Encontrar el cause_code marcado como CONSISTENT en maintenance_record.txt
maint = (exhibits / "maintenance_record.txt").read_text()
cause_match = re.search(r"^(\w+):\s*CONSISTENT\b", maint, re.MULTILINE)
assert cause_match, "Consistent cause not found in maintenance_record.txt"
cause_code = cause_match.group(1)

# 3. Extraer la hora de reefer_alarm y el dock en telematics.txt
telematics = (exhibits / "telematics.txt").read_text()
alarm_match = re.search(
    rf"^(\d{{2}}):(\d{{2}})\s+unit\s+{re.escape(unit)}\s+dock\s+(\S+)\s+event=reefer_alarm\b",
    telematics,
    re.MULTILINE,
)
assert alarm_match, "reefer_alarm not found in telematics.txt"
hhmm = f"{alarm_match.group(1)}{alarm_match.group(2)}"
dock_id = alarm_match.group(3)

# 4. Verificar consistencia con dock_receipt.txt y sensor_reel_b.txt
receipt = (exhibits / "dock_receipt.txt").read_text()
assert re.search(rf"^dock\s+{re.escape(dock_id)}\s+unit\s+{re.escape(unit)}\b", receipt, re.MULTILINE)

reel_b = (exhibits / "sensor_reel_b.txt").read_text().splitlines()[1:]
temps = [(line.split()[0], float(line.split()[1])) for line in reel_b]
drops = [
    (t1, v1, t2, v2, round(v2 - v1, 2))
    for (t1, v1), (t2, v2) in zip(temps, temps[1:])
    if v2 - v1 <= -1.0
]

print(f"Unit: {unit}")
print(f"Cause: {cause_code}")
print(f"Alarm HHMM: {hhmm}")
print(f"Dock: {dock_id}")
print(f"Product temp drops: {drops}")
print(f"Flag: HVM{{{cause_code}_{hhmm}_{dock_id}}}")
```

## Resultado

`HVM{cold_snap_1253_D-15}`

## Lecciones aprendidas

- En investigaciones forenses, los relatos declarativos (como memorandos o declaraciones iniciales) deben tratarse únicamente como hipótesis y contrastarse siempre con telemetría objetiva y registros de mantenimiento.
- Automatizar la validación cruzada entre múltiples bitácoras reduce errores de lectura manual y deja evidencia reproducible de cada hallazgo.
