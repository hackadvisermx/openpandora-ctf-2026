# 72 — 24-static-gates

**Categoría:** crypto  
**Puntos:** 200  
**ID CTFd:** 96  

## Objetivo

Encontrar el camino de costo mínimo sobre aristas con `verdict == "PASS_VERIFIED"` desde `v1.2.0_START` hasta `v1.2.24_LAUNCH` en `c03_gate_graph_event_open_01.json` y utilizar los tokens del camino para descifrar `ciphertext_hex`.

## Análisis paso a paso

1. El archivo `c03_gate_graph_event_open_01.json` describe un grafo dirigido con nodos `start` (`v1.2.0_START`), `target` (`v1.2.24_LAUNCH`), un campo `ciphertext_hex` y una lista de aristas `edges`.
2. Cada arista contiene los campos `from`, `to`, `cost`, `verdict` y `seal_token`. Las instrucciones indican:
   - Filtrar exclusivamente las aristas cuyo `verdict` sea `"PASS_VERIFIED"` (descartando las aristas trampa como `"STATIC_FIX"`).
   - Hallar el camino de costo mínimo desde `start` hasta `target`.
   - Unir los `seal_token` de las aristas del camino con `|` (`"|".join(tokens)`).
   - Calcular el SHA-256 de esa cadena y aplicarlo como máscara XOR repetida sobre `ciphertext_hex`.
3. Al ejecutar el algoritmo de Dijkstra sobre el subgrafo filtrado se obtiene el camino óptimo con un costo total de `48` distribuido en `24` aristas.
4. Al derivar la clave SHA-256 a partir de los 24 `seal_token` concatenados con `|` y aplicar XOR sobre `ciphertext_hex`, se recupera la flag en ASCII.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
import hashlib
import heapq
import json

with open("c03_gate_graph_event_open_01.json", "r", encoding="utf-8") as f:
    data = json.load(f)

adj = {}
for edge in data["edges"]:
    if edge["verdict"] == "PASS_VERIFIED":
        adj.setdefault(edge["from"], []).append(
            (edge["cost"], edge["to"], edge["seal_token"])
        )

pq = [(0, data["start"], [])]
best = {}
tokens = None

while pq:
    cost, node, path_tokens = heapq.heappop(pq)
    if node in best and best[node] <= cost:
        continue
    best[node] = cost
    if node == data["target"]:
        print(f"Costo mínimo: {cost}, aristas: {len(path_tokens)}")
        tokens = path_tokens
        break
    for w, nxt, tok in adj.get(node, []):
        heapq.heappush(pq, (cost + w, nxt, path_tokens + [tok]))

assert tokens is not None
key = hashlib.sha256("|".join(tokens).encode("ascii")).digest()
ct = bytes.fromhex(data["ciphertext_hex"])
flag = bytes(ct[i] ^ key[i % len(key)] for i in range(len(ct)))
print(flag.decode("ascii"))
EOF
```

## Resultado

`HVM{50eb3866047d1e0c444aa6a7}`

## Lecciones aprendidas

- En grafos con restricciones de validez sobre las aristas, filtrar primero por el predicado permitido (`PASS_VERIFIED`) evita caer en atajos inválidos de menor peso aparente (`STATIC_FIX`).
- El algoritmo de Dijkstra garantiza el camino de costo mínimo siempre que todos los pesos sean no negativos.
