# 06 — queue-incident

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 11  
**Archivo(s):** `queue-incident.zip` (`README.txt`, `send_log.jsonl`, `broker_log.txt`)

## Objetivo

Reconciliar los registros `send_log.jsonl` (reloj del emisor) y `broker_log.txt` (reloj del broker), alinear ambos relojes mediante el evento `SYNC` compartido, identificar la cola afectada por eventos `DISPUTE` y obtener la secuencia `ACK` del último trabajo válido previo al primer `DISPUTE`.

## Análisis paso a paso

1. **Lectura de las instrucciones (`README.txt`):** el formato esperado de la flag es `HVM{lch_<queue>_<6-digit sequence>}`. Se indica explícitamente que el reloj del broker está adelantado respecto al del emisor y que ambos comparten un latido `SYNC` con identificador común.
2. **Alineación de relojes:**
   - En `send_log.jsonl`: `{"ts": 500, "event": "SYNC", "sync_id": "SYNC-5705"}`.
   - En `broker_log.txt`: `ts=541 SYNC id=SYNC-5705`.
   - El desfase es de `+41` unidades en el reloj del broker (`ts_broker = ts_sender + 41`).
3. **Detección de eventos `DISPUTE`:** al filtrar `broker_log.txt` por eventos `DISPUTE`, solo aparecen dos entradas y ambas pertenecen a la cola `dispatch`:
   - `ts=2319 DISPUTE queue=dispatch job=DI-4104 seq=869832 reason=payload_hash_mismatch`
   - `ts=2504 DISPUTE queue=dispatch job=DI-4105 seq=869932 reason=payload_hash_mismatch`
4. **Identificación del último `ACK` válido previo:** ordenando cronológicamente los eventos de la cola `dispatch` antes de `ts=2319` (`ts_sender = 2278`), el último `ACK` corresponde a `job=DI-4103` en `ts=2014` (`ts_sender = 1945`) con `seq=869732`.

## Procedimiento reproducible

Descomprimir el paquete y ejecutar el script de reconciliación en Python:

```bash
unzip -o queue-incident.zip
python3 - <<'EOF'
import json

with open("send_log.jsonl", "r", encoding="utf-8") as f:
    sends = [json.loads(line) for line in f if line.strip()]

with open("broker_log.txt", "r", encoding="utf-8") as f:
    broker_lines = [line.strip() for line in f if line.strip()]

sync_send = next(x["ts"] for x in sends if x.get("event") == "SYNC")

broker_events = []
sync_broker = None
for line in broker_lines:
    parts = line.split()
    ts = int(parts[0].split("=")[1])
    ev = parts[1]
    kv = dict(p.split("=", 1) for p in parts[2:])
    if ev == "SYNC":
        sync_broker = ts
    else:
        broker_events.append((ts, ev, kv))

offset = sync_broker - sync_send
print(f"Desfase de relojes (broker - sender): +{offset}")

disputes = [e for e in broker_events if e[1] == "DISPUTE"]
affected_queues = sorted({e[2]["queue"] for e in disputes})
print("Colas afectadas:", affected_queues)

queue = affected_queues[0]
first_dispute_ts = min(e[0] for e in disputes if e[2]["queue"] == queue)
valid_acks = [
    e for e in broker_events
    if e[1] == "ACK" and e[2]["queue"] == queue and e[0] < first_dispute_ts
]
last_ack = max(valid_acks, key=lambda e: e[0])

print(f"Primer DISPUTE en '{queue}': broker ts={first_dispute_ts}")
print(f"Último ACK válido previo: job={last_ack[2]['job']}, seq={last_ack[2]['seq']}")
print(f"Flag: HVM{{lch_{queue}_{last_ack[2]['seq']}}}")
EOF
```

## Resultado

`HVM{lch_dispatch_869732}`

## Lecciones aprendidas

- Al correlacionar registros distribuidos de distintos servicios, es indispensable calcular primero el desfase de relojes (*clock skew*) mediante eventos de sincronización compartidos antes de comparar marcas de tiempo.
- Los logs pueden llegar desordenados; ordenar por marca de tiempo normalizada evita seleccionar un evento posterior como si fuera el último estado válido.
