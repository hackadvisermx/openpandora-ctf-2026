# 96 — Blinders

- **Categoría:** `crypto`
- **Puntos:** `500`
- **ID CTFd:** `116`

## Objetivo

Recuperar en 16 rondas consecutivas el elemento faltante $x \in \{0, \dots, 255\}$ del conjunto ordenado $S = \{0, \dots, 255\} \setminus \{x\}$ usando como máximo dos consultas al oráculo de firma ciega sobre `NIST256p` en `nc ctf.openpandora.tech 18110`.

## Análisis paso a paso

1. **Modelo del oráculo (`chall.py`):**
   En cada ronda, el servidor elige un entero secreto $x \in [0, 255]$ y define $S = [i \text{ for } i \in \text{range}(256) \text{ if } i \ne x]$. Para cada consulta `handle(client_eid)`, genera un escalar aleatorio $k \pmod{n}$ y devuelve:
   - `eids = [H(id) * k for id in S]` (en el orden estricto de `S`),
   - `deid = client_eid * k`.

2. **Homomorfismo aditivo de la multiplicación escalar:**
   Como $(P + Q) \cdot k = P \cdot k + Q \cdot k$ en la curva elíptica `NIST256p`, si enviamos la suma de los puntos pares:
   $$\text{even\_pt} = \sum_{i \in \{0, 2, \dots, 254\}} H(i)$$
   entonces cuando $x$ es impar ($x \notin \{0, 2, \dots, 254\}$), todos los términos de la suma están presentes en `eids`. Sin embargo, la posición de cada elemento par $2j$ en `eids` depende de si $2j < x$ (índice $2j$) o $2j > x$ (índice $2j - 1$).

3. **Identificación exacta en $O(256)$ sumas incrementales:**
   - **Consulta 1 (`even_pt`):** Probamos los 128 candidatos impares $x' \in \{1, 3, \dots, 255\}$. Al pasar de $x' = 2m - 1$ a $x' = 2m + 1$, únicamente el elemento $2m$ cambia de posición (`eids[2m - 1]` pasa a `eids[2m]`), por lo que la suma esperada se actualiza en $O(1)$. Si coincide con `deid`, determinamos $x = x'$.
   - **Consulta 2 (`odd_pt`, solo si $x$ es par):** Si ningún candidato impar coincidió, enviamos `odd_pt = sum(H(i) for i in odd)` y repetimos el barrido incremental sobre $x' \in \{0, 2, \dots, 254\}$.
   - Con $x$ identificado, enviamos `submit <sha256(",".join(map(str, S)))>` y tras 16 rondas el servicio imprime la bandera.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py` (requiere `ecdsa`):

```python
#!/usr/bin/env python3
import ast
import hashlib
import socket

from ecdsa.curves import NIST256p
from ecdsa.ellipticcurve import INFINITY, Point
from ecdsa.numbertheory import jacobi, square_root_mod_prime

curve = NIST256p.curve
HOST = "ctf.openpandora.tech"
PORT = 18110


def H(id_val: int) -> Point:
    a, b, p = curve.a(), curve.b(), curve.p()
    x = int.from_bytes(hashlib.sha256(f"id={id_val}".encode()).digest(), "big")
    while jacobi((x**3 + a * x + b) % p, p) != 1:
        x += 1
    y = square_root_mod_prime((x**3 + a * x + b) % p, p)
    return Point(curve, x, y)


def sum_points(pts):
    acc = INFINITY
    for pt in pts:
        acc = acc + pt
    return acc


class BlindersClient:
    def __init__(self, host: str, port: int):
        self.s = socket.create_connection((host, port), timeout=15)
        self.f = self.s.makefile("rwb", buffering=0)

    def handle(self, pt: Point):
        self.f.write(f"handle {pt.x()} {pt.y()}\n".encode())
        eids_raw = ast.literal_eval(self.f.readline().decode().strip())
        deid_raw = ast.literal_eval(self.f.readline().decode().strip())
        return [Point(curve, x, y) for x, y in eids_raw], Point(curve, *deid_raw)

    def submit(self, S):
        h = hashlib.sha256(",".join(map(str, S)).encode()).hexdigest()
        self.f.write(f"submit {h}\n".encode())
        return self.f.readline().decode().strip()

    def readline(self):
        return self.f.readline().decode().strip()


def find_missing_odd(eids, deid):
    cur = eids[0] + sum_points(eids[1:254:2])
    if cur == deid:
        return 1
    for m in range(1, 128):
        cur = cur + (-eids[2 * m - 1]) + eids[2 * m]
        if cur == deid:
            return 2 * m + 1
    return None


def find_missing_even(eids, deid):
    cur = sum_points(eids[0:255:2])
    if cur == deid:
        return 0
    for m in range(1, 128):
        cur = cur + (-eids[2 * m - 2]) + eids[2 * m - 1]
        if cur == deid:
            return 2 * m
    return None


def main():
    h_pts = [H(i) for i in range(256)]
    even_pt = sum_points(h_pts[0::2])
    odd_pt = sum_points(h_pts[1::2])
    client = BlindersClient(HOST, PORT)

    for rnd in range(16):
        eids1, deid1 = client.handle(even_pt)
        missing = find_missing_odd(eids1, deid1)
        if missing is None:
            eids2, deid2 = client.handle(odd_pt)
            missing = find_missing_even(eids2, deid2)
        assert missing is not None, f"Round {rnd} failed"
        S = [i for i in range(256) if i != missing]
        res = client.submit(S)
        print(f"Round {rnd + 1}/16: missing={missing} -> {res}")
        assert res == "OK!"

    print("FLAG:", client.readline())


if __name__ == "__main__":
    main()
```

```bash
uv run --with ecdsa python3 solve.py
```

## Resultado

`HVM{w5_blinders_fcd8a438}`

## Lecciones aprendidas

- Cuando un protocolo ciega elementos de una lista sin permutarlos aleatoriamente, la posición de los elementos filtrados filtra información estructural.
- La linealidad de la multiplicación escalar en curvas elípticas permite comprobar pertenencia de subconjuntos enteros en una sola consulta mediante sumas de puntos.
