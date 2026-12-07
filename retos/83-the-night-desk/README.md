# 83 — the-night-desk

- **Categoría:** `misc`
- **Puntos:** `300`
- **ID CTFd:** `17`

## Objetivo

Reconciliar la copia de respaldo de la terminal (`terminal_backup_extract.json`) con el sobre de viaje sellado (`trip_envelope.json`) para reconstruir la credencial de sesión `ND-<seal>-<gate>-<stamp_roll>`, consultar la API del escritorio nocturno (`https://tools.openpandora.tech/desk`), desbloquear las entradas selladas y determinar el código de falla y la secuencia de tres eventos en `HVM{desk_<FAULT_CODE>_<event>-<event>-<event>}`.

## Análisis paso a paso

1. **Etapa 1 — Reconstrucción de la credencial:**
   - En `trip_envelope.json`, la carga en disputa corresponde al remolque `TR-63` con sello parcial `41••48` (el registro interno `misfiled_carbon` de `TR-54` es un señuelo).
   - En `terminal_backup_extract.json`, dentro de `desk_stubs` para `TR-63`, descartamos `LD-3157` (un viaje anterior según `gate_register_notes`) y seleccionamos `LD-3172` con `seal_no: "411048"` y `gate: 6`.
   - Sumando los códigos numéricos de `checkpoint_stamps` en `trip_envelope.json`:
     `8525 + 6065 + 1741 + 3211 + 5317 = 24859`, y aplicando `(24859 % 9000) + 1000 = 7859`.
   - La credencial resultante es `ND-411048-6-7859`.

2. **Etapa 2 — Consulta y desbloqueo en el escritorio (`/desk`):**
   - Autenticamos con `POST /desk/auth` enviando `{"credential": "ND-411048-6-7859"}` y enviamos `X-Desk-Credential: ND-411048-6-7859` en las peticiones posteriores.
   - Al consultar `GET /desk/ledger`, las entradas selladas piden referencias presentes en `load_table` / `trip_envelope.json` (como `LD-3172` o el `tare_kg` / `driver_badge` correspondiente) mediante `POST /desk/unlock`.
   - Desbloquear la entrada `18` (`GATE_OUT` de `LD-3172`) encola la entrada `24` (`REWEIGH`), y desbloquear la `24` encola la entrada `25` (`BENCH`).

3. **Etapa 3 — Hallazgo de auditoría:**
   - La entrada `25` reporta: `Bench report, load LD-3172: seal number posted twice across the bay. AUDIT TRAIL 18 · 24 · 25`.
   - En la taxonomía de `HANDOUT.txt` (y entre los códigos aún abiertos en `discrepancy_worksheet.json`), `"seal number posted twice across the bay"` corresponde a `SEAL_DUPLICATE`.
   - Combinando el código y los tres eventos en orden (`18`, `24`, `25`), obtenemos `HVM{desk_SEAL_DUPLICATE_18-24-25}`.

## Procedimiento reproducible

1. Ejecutar el siguiente script Python en el directorio que contiene `terminal_backup_extract.json` y `trip_envelope.json`:

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

BASE_URL = "https://tools.openpandora.tech/desk"
backup = json.loads(Path("terminal_backup_extract.json").read_text())
envelope = json.loads(Path("trip_envelope.json").read_text())

# 1. Reconstruir credencial
trailer = envelope["trailer"]
seal_pattern = envelope["seal_verification_stamp"]["reads"]  # "41••48"
prefix, suffix = seal_pattern[:2], seal_pattern[-2:]

stub = next(
    s for s in backup["desk_stubs"]
    if s["trailer"] == trailer
    and s["seal_no"].startswith(prefix)
    and s["seal_no"].endswith(suffix)
)

total_code = sum(int(c["code"]) for c in envelope["checkpoint_stamps"])
stamp_roll = (total_code % 9000) + 1000
credential = f"{stub['stub_left']}-{stamp_roll}"
print("Credential:", credential)

# 2. Autenticar y consultar el ledger
def api(path, method="GET", body=None):
    headers = {"X-Desk-Credential": credential}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    req = Request(f"{BASE_URL}{path}", data=data, headers=headers, method=method)
    with urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())

print("Auth:", api("/auth", "POST", {"credential": credential}))
ledger = api("/ledger")
for entry in ledger["entries"]:
    if entry.get("detail"):
        print(f"[{entry['idx']:02d}] {entry['kind']}: {entry['detail']}")
```

## Resultado

`HVM{desk_SEAL_DUPLICATE_18-24-25}`

## Lecciones aprendidas

- En retos de conciliación documental con múltiples señuelos (*misfiled carbon*, cargas canceladas, viajes previos), cruzar dos identificadores independientes (remolque y dígitos visibles del sello) evita errores que podrían activar bloqueos por intentos fallidos.
- Inspeccionar el flujo completo de estados en servicios con *unlock* progresivo permite rastrear la cadena de evidencia exacta (`18 -> 24 -> 25`) sin adivinar valores.
