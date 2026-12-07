# 82 — the-ceremony-audit

- **Categoría:** `crypto`
- **Puntos:** `300`
- **ID CTFd:** `16`

## Objetivo

Auditar los registros `ISSUANCE.json`, `TRANSCRIPT.json`, `REGISTRY.json` y `HSM.json` para identificar las llaves afectadas según las reglas de `README.txt` y construir la bandera con el formato `HVM{audit_<2-digit count>_K-<lowest key id>_<cause code>}`.

## Análisis paso a paso

1. **Criterios de auditoría (`README.txt`):**
   Una llave se considera **afectada** si cumple simultáneamente tres condiciones:
   - Aparece en `ISSUANCE.json`.
   - **No** tiene transcripción de ceremonia en `TRANSCRIPT.json`.
   - Su estado en `REGISTRY.json` es `"active"` (se excluyen llaves `"test"` y `"revoked"`).

2. **Conciliación de los 41 registros de emisión (`ISSUANCE.json`):**
   - **6** llaves cuentan con transcripción en `TRANSCRIPT.json` (`K-3100`, `K-3739`, `K-4736`, `K-5345`, `K-8119`, `K-8639`) y están activas: no afectadas.
   - **3** llaves figuran como `"test"` en `REGISTRY.json` (`K-1396`, `K-4707`, `K-8008`, lote `B-TST`): excluidas.
   - **2** llaves figuran como `"revoked"` en `REGISTRY.json` (`K-3672`, `K-6374`): excluidas.
   - Las **30** llaves restantes están `"active"` y ausentes de `TRANSCRIPT.json`: todas están afectadas.

3. **Identificador mínimo y código de causa (`HSM.json`):**
   - Ordenando numéricamente las 30 llaves afectadas (`K-6892` a `K-9905`), el menor identificador es **`K-6892`**.
   - Todas las llaves afectadas pertenecen al lote **`B-331`**.
   - Al consultar `"batch": "B-331"` con `"event": "batch_open"` en `HSM.json`, se obtiene `"reason": "late_entry"`.

## Procedimiento reproducible

1. Ejecutar el siguiente script Python en el directorio que contiene los archivos JSON del reto:

```python
import json
from pathlib import Path

BASE = Path(".")

issuance = json.loads((BASE / "ISSUANCE.json").read_text())
transcript = json.loads((BASE / "TRANSCRIPT.json").read_text())
registry = json.loads((BASE / "REGISTRY.json").read_text())
hsm = json.loads((BASE / "HSM.json").read_text())

transcript_keys = {entry["key_id"] for entry in transcript}

affected = [
    entry
    for entry in issuance
    if entry["key_id"] not in transcript_keys
    and registry.get(entry["key_id"]) == "active"
]

affected_ids = sorted(
    {entry["key_id"] for entry in affected},
    key=lambda k: int(k.split("-")[1]),
)
batches = {entry["batch"] for entry in affected}
assert len(batches) == 1, f"Expected single affected batch, got {batches}"
batch_id = next(iter(batches))

cause = next(
    ev["reason"]
    for ev in hsm
    if ev.get("event") == "batch_open" and ev.get("batch") == batch_id
)

flag = f"HVM{{audit_{len(affected_ids):02d}_{affected_ids[0]}_{cause}}}"
print(flag)
```

## Resultado

`HVM{audit_30_K-6892_late_entry}`

## Lecciones aprendidas

- En auditorías de ceremonias de generación de llaves (HSM/KMS), la conciliación debe cruzar siempre emisión, transcripción criptográfica y estado actual del registro para evitar falsos positivos con llaves de prueba o revocadas.
- Verificar invariantes como que todas las llaves afectadas pertenezcan al mismo lote (`len(batches) == 1`) confirma la raíz del incidente antes de reportar el resultado.
