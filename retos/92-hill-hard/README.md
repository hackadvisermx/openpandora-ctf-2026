# 92 — Hill Hard

- **Categoría:** `crypto`
- **Puntos:** `500`
- **ID CTFd:** `149`

## Objetivo

Analizar `hill-hard_chal.py`, aprovechar las propiedades lineales del cifrado de Hill módulo `95` ($95 = 5 \times 19$) junto con las 14 consultas permitidas al oráculo XOR para recuperar el subespacio relevante de la matriz secreta $A$ y cifrar `fakeflag2` en `ctf.openpandora.tech:18145`.

## Análisis paso a paso

1. **Reducción dimensional al subespacio de índices `6..18`:**
   `stov(s)` mapea ASCII imprimible (`32..126`) a `0..94`, y `encrypt(s)` calcula $A \cdot \text{stov}(s) \pmod{95}$ con una matriz invertible $A \in \mathbb{Z}_{95}^{20 \times 20}$.
   Tanto `fakeflag` como `fakeflag2` comparten el prefijo `"lactf{"` (`0..5`) y el sufijo `"}"` (`19`), difiriendo únicamente en 13 letras minúsculas en `6..18` (cuyos valores `stov` están en $[65, 90]$). Por ello, solo necesitamos las 13 columnas $A e_6, \dots, A e_{18} \pmod{95}$ y los 13 caracteres centrales de `fakeflag`.

2. **Consulta base y anulación de posiciones conocidas:**
   El oráculo devuelve $A \cdot (\text{stov}(\text{guess}) \oplus \text{stov}(\text{fakeflag})) \pmod{95}$.
   - Al fijar `"lactf{"` y `"}"` en cada consulta, el XOR es `0` en las 7 posiciones conocidas.
   - Para cualquier minúscula $v_2[i] \in [65, 90]$, el bit `64` es `1` y el bit `32` es `0`. Enviando $q_0 = \text{"lactf\{"} + \text{"`"} \times 13 + \text{"\}"}$ (`stov('`') = 64`), obtenemos:
     $$y^{(0)} \equiv \sum_{i=6}^{18} (v_2[i] - 64)(A e_i) \pmod{95}.$$

3. **Recuperación de las 13 columnas con 13 consultas adicionales:**
   Al cambiar `'`'` (`64`) por `'@'` (`32`) únicamente en el índice $i \in \{6, \dots, 18\}$, se cumple $(32 \oplus v_2[i]) - (64 \oplus v_2[i]) = (v_2[i] + 32) - (v_2[i] - 64) = 96 \equiv 1 \pmod{95}$. Así, $y^{(i-5)} - y^{(0)} \equiv A e_i \pmod{95}$ directamente.

4. **Resolución del sistema lineal mod `95` y cifrado de `fakeflag2`:**
   Formamos la matriz $M = [A e_6 \mid \dots \mid A e_{18}] \in \mathbb{Z}_{95}^{20 \times 13}$, resolvemos $M x \equiv y^{(0)}$ módulo $5$ y módulo $19$ mediante eliminación gaussiana y combinamos por CRT para obtener `fakeflag`. Finalmente, por linealidad:
   $$f_2 \equiv f + M \cdot (\text{stov}(\text{fakeflag2})[6:19] - \text{stov}(\text{fakeflag})[6:19]) \pmod{95}.$$

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py`:

```python
#!/usr/bin/env python3
import socket

HOST = "ctf.openpandora.tech"
PORT = 18145
N = 20
MOD = 95


def stov(s: str) -> list[int]:
    return [ord(c) - 32 for c in s]


def vtos(v: list[int]) -> str:
    return "".join(chr((x % MOD) + 32) for x in v)


def solve_linear_mod_p(A: list[list[int]], b: list[int], p: int) -> list[int]:
    """Resuelve A * x = b (mod p) para matriz A de rango completo por columnas."""
    m = len(A)
    k = len(A[0])
    M = [[A[r][c] % p for c in range(k)] + [b[r] % p] for r in range(m)]

    pivot_row = 0
    for col in range(k):
        sel = None
        for r in range(pivot_row, m):
            if M[r][col] % p != 0:
                sel = r
                break
        if sel is None:
            raise ValueError(f"Matrix is rank-deficient mod {p}")
        M[pivot_row], M[sel] = M[sel], M[pivot_row]

        inv = pow(M[pivot_row][col], -1, p)
        for c in range(col, k + 1):
            M[pivot_row][c] = (M[pivot_row][c] * inv) % p

        for r in range(m):
            if r != pivot_row and M[r][col] != 0:
                factor = M[r][col]
                for c in range(col, k + 1):
                    M[r][c] = (M[r][c] - factor * M[pivot_row][c]) % p

        pivot_row += 1

    return [M[i][k] for i in range(k)]


def solve_linear_mod_95(A: list[list[int]], b: list[int]) -> list[int]:
    """Resuelve A * x = b (mod 95) combinando F_5 y F_19 con CRT."""
    x5 = solve_linear_mod_p(A, b, 5)
    x19 = solve_linear_mod_p(A, b, 19)
    return [(x5[i] * 76 + x19[i] * 20) % 95 for i in range(len(x5))]


class Remote:
    def __init__(self, host: str, port: int):
        self.sock = socket.create_connection((host, port), timeout=10)
        self.buf = b""

    def recv_until(self, marker: bytes) -> bytes:
        while marker not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise EOFError("Connection closed")
            self.buf += chunk
        idx = self.buf.index(marker) + len(marker)
        out = self.buf[:idx]
        self.buf = self.buf[idx:]
        return out

    def recv_line(self) -> str:
        return self.recv_until(b"\n").decode().rstrip("\r\n")

    def send_line(self, line: str) -> None:
        self.sock.sendall((line + "\n").encode())

    def close(self) -> None:
        self.sock.close()


def main() -> None:
    rem = Remote(HOST, PORT)
    try:
        rem.recv_until(b"It reads:\n")
        f_str = rem.recv_line()
        f_vec = stov(f_str)

        base = "lactf{" + "`" * 13 + "}"
        rem.recv_until(b"Enter your guess: ")
        rem.send_line(base)
        y0 = stov(rem.recv_line())

        cols = []
        for i in range(6, 19):
            rem.recv_until(b"Enter your guess: ")
            q = base[:i] + "@" + base[i + 1 :]
            rem.send_line(q)
            yi = stov(rem.recv_line())
            cols.append([(yi[r] - y0[r]) % MOD for r in range(N)])

        M = [[cols[c][r] for c in range(13)] for r in range(N)]
        x = solve_linear_mod_95(M, y0)
        v2_mid = [xi + 64 for xi in x]

        rem.recv_until(b"Encrypt me:\n")
        fakeflag2 = rem.recv_line()
        u = stov(fakeflag2)

        diff = [u[6 + c] - v2_mid[c] for c in range(13)]
        f2_vec = [
            (f_vec[r] + sum(M[r][c] * diff[c] for c in range(13))) % MOD
            for r in range(N)
        ]
        f2_str = vtos(f2_vec)

        rem.recv_until(b"Enter your guess: ")
        rem.send_line(f2_str)

        rest = b""
        while True:
            try:
                chunk = rem.sock.recv(4096)
                if not chunk:
                    break
                rest += chunk
            except OSError:
                break
        print((rem.buf + rest).decode(errors="replace").strip())
    finally:
        rem.close()


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_hill_hard_72d76d2e978a}`

## Lecciones aprendidas

- Aprovechar la estructura conocida del formato de entrada permite restringir el álgebra lineal únicamente al subespacio de incógnitas reales, reduciendo drásticamente el número de consultas necesarias.
- Combinar aritmética XOR con diferencias congruentes a `1 (mod 95)` permite aislar columnas individuales de la matriz lineal secreta.
