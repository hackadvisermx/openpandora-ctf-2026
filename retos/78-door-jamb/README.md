# 78 — door-jamb

- **Categoría:** `rev`
- **Puntos:** `250`
- **ID CTFd:** `100`

## Objetivo

Determinar la única coordenada `x` abierta en cada capa de colisionadores definida en `c07_hall_colliders_event_open_01.json`, derivar la clave mediante `SHA-256` y descifrar `ciphertext_hex` para obtener la bandera.

## Análisis paso a paso

1. **Estructura del archivo de datos (`c07_hall_colliders_event_open_01.json`):**
   El JSON describe un dominio discreto `domain_x_inclusive` (`[x_lo, x_hi]`), una lista de capas `walls` ordenadas por su campo `layer` y un texto cifrado `ciphertext_hex`. Cada capa contiene múltiples intervalos bloqueados (`colliders`) con límites `[x_min, x_max]`.

2. **Búsqueda de la coordenada abierta por capa:**
   Para cada capa (en orden ascendente de `layer`), evaluamos todos los enteros `x` en `[x_lo, x_hi]` y conservamos aquel que no pertenece a ningún intervalo `[x_min, x_max]` de sus colisionadores. En cada capa existe exactamente una coordenada libre.

3. **Derivación de la clave y descifrado:**
   Las coordenadas abiertas se concatenan como enteros separados por comas (`",".join(str(x) for x in open_xs)`), se calcula el resumen `SHA-256` en bytes y se aplica XOR cíclico (`digest[i % len(digest)]`) sobre `ciphertext_hex`.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` junto a `c07_hall_colliders_event_open_01.json`:

```python
import hashlib
import json
from pathlib import Path


def solve(json_path: Path) -> str:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    x_lo, x_hi = data["domain_x_inclusive"]
    walls = sorted(data["walls"], key=lambda w: w["layer"])

    open_xs: list[int] = []
    for wall in walls:
        candidates = [
            x
            for x in range(x_lo, x_hi + 1)
            if not any(c["x_min"] <= x <= c["x_max"] for c in wall["colliders"])
        ]
        if len(candidates) != 1:
            raise ValueError(
                f"Layer {wall['layer']} expected 1 open x, got {candidates}"
            )
        open_xs.append(candidates[0])

    key_input = ",".join(str(x) for x in open_xs)
    digest = hashlib.sha256(key_input.encode("utf-8")).digest()
    ciphertext = bytes.fromhex(data["ciphertext_hex"])
    plaintext = bytes(
        b ^ digest[i % len(digest)] for i, b in enumerate(ciphertext)
    )

    print(f"Open x coordinates: {open_xs}")
    print(f"Key string: {key_input}")
    print(f"SHA-256 hex: {digest.hex()}")
    flag = plaintext.decode("utf-8")
    print(f"Flag: {flag}")
    return flag


if __name__ == "__main__":
    solve(Path(__file__).with_name("c07_hall_colliders_event_open_01.json"))
```

2. Ejecutar el script:

```bash
python3 solve.py
```

## Resultado

`HVM{f1ce48a67a60c417538f7132}`

## Lecciones aprendidas

- En problemas de ingeniería inversa basados en geometría o colisiones discretas, modelar las restricciones como conjuntos o intervalos finitos permite resolver cada capa de forma exacta y verificable.
- Validar invariantes durante la ejecución (por ejemplo, comprobar `len(candidates) == 1`) asegura que la interpretación del formato de entrada sea correcta antes de derivar la clave.
