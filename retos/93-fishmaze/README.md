# 93 — FishMaze

- **Categoría:** `misc`
- **Puntos:** `300`
- **ID CTFd:** `142`

## Objetivo

Inspeccionar el juego web en `http://ctf.openpandora.tech:18138/`, comprender la interfaz del *kernel* `player_kernel(mapdata_ref, auxdata_ref, out_ref)` y calcular la ruta más corta en `map1.json` para escapar del laberinto de `77x77` en menos de 128 pasos y obtener la bandera.

## Análisis paso a paso

1. **Contrato del *kernel* (`index.html`):**
   El HTML incluye un bloque oculto que documenta la firma de `player_kernel(mapdata_ref, auxdata_ref, out_ref)`:
   - `out_ref[0]` indica la acción (`0`: quieto, `1`: izquierda, `2`: derecha, `3`: arriba, `4`: abajo).
   - `out_ref[1:]` se copia a `auxdata_ref` (`shape (64,)`) entre turnos como memoria persistente.
   - `out_ref.at[i].set(val)` modifica el arreglo en sitio.

2. **Búsqueda de ruta mínima en `/static/map1.json`:**
   El mapa es una matriz booleana de `77x77` donde el jugador inicia en el centro `(38, 38)`. Ejecutando **BFS** hasta el borde de la cuadrícula encontramos una ruta mínima de 69 pasos hasta `(23, 0)` más 1 paso adicional hacia la izquierda (`1`) para salir del mapa (70 turnos en total, muy por debajo del límite de 128).

3. **Codificación del *kernel* determinista:**
   Usando `auxdata_ref[0]` como contador de pasos (`step`) y seleccionando la acción mediante `sum((step == i) * act)`, enviamos el *kernel* a `/submit_kernel` y recibimos la bandera en `gametrace.flag`.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py`:

```python
#!/usr/bin/env python3
import json
import urllib.parse
import urllib.request
from collections import deque

BASE_URL = "http://ctf.openpandora.tech:18138"


def find_escape_path(grid):
    n = len(grid)
    start = (n // 2, n // 2)
    queue = deque([(start, [])])
    visited = {start}
    moves = [(1, (0, -1)), (2, (0, 1)), (3, (-1, 0)), (4, (1, 0))]

    while queue:
        (r, c), path = queue.popleft()
        if r == 0 or r == n - 1 or c == 0 or c == n - 1:
            if c == 0:
                return path + [1]
            if c == n - 1:
                return path + [2]
            if r == 0:
                return path + [3]
            return path + [4]
        for action, (dr, dc) in moves:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append(((nr, nc), path + [action]))
    raise RuntimeError("No escape path found")


def main():
    with urllib.request.urlopen(f"{BASE_URL}/static/map1.json", timeout=15) as resp:
        grid = json.loads(resp.read().decode())

    path = find_escape_path(grid)
    expr = " + ".join(f"(step == {i}) * {act}" for i, act in enumerate(path))
    kernel_code = (
        "def player_kernel(mapdata_ref, auxdata_ref, out_ref):\n"
        "    step = auxdata_ref[0]\n"
        "    out_ref.at[1].set(step + 1)\n"
        f"    action = {expr}\n"
        "    out_ref.at[0].set(action)\n"
    )

    body = urllib.parse.urlencode({"kernel_input": kernel_code}).encode()
    req = urllib.request.Request(f"{BASE_URL}/submit_kernel", data=body, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode())

    print("Flag:", result["gametrace"]["flag"])


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_fishmaze_bbb46adec527}`

## Lecciones aprendidas

- En retos basados en *kernels* tipo JAX/Pallas con memoria auxiliar limitada (`auxdata_ref`) y mapa estático conocido, precalcular la ruta óptima con BFS en el cliente y codificarla como una tabla de decisión aritmética (`(step == i) * action`) evita bifurcaciones complejas dentro del *kernel*.
