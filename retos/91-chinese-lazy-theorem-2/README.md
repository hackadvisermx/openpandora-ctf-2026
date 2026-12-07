# 91 — Chinese Lazy Theorem 2

- **Categoría:** `crypto`
- **Puntos:** `500`
- **ID CTFd:** `118`

## Objetivo

Analizar `chinese-lazy-theorem-2.py`, reconstruir el secreto `target` en $\mathbb{Z}/n\mathbb{Z}$ ($n = 30 \cdot p \cdot q$) usando únicamente dos consultas modulares (`modulus <= max(p, q)`) y 30 intentos de adivinación en el servicio `ctf.openpandora.tech:18112`.

## Análisis paso a paso

1. **Parámetros del servidor:**
   Al conectar, el servicio genera dos primos `p` y `q` de 512 bits, define `n = p * q * 2 * 3 * 5 = 30 * p * q`, elige `target = randint(1, n)` e imprime `p` y `q`.

2. **Consultas al oráculo modular:**
   El menú permite 2 consultas `target % modulus` con `0 < modulus <= max(p, q)`. Como tanto `p` como `q` cumplen `<= max(p, q)`, consultamos directamente `rp = target % p` y `rq = target % q`.

3. **Teorema Chino del Resto (CRT) y espacio restante:**
   Como $\gcd(p, q) = 1$, el CRT determina de manera única `x0 = target % (p * q)` mediante:
   `x0 = rp + p * (((rq - rp) * pow(p, -1, q)) % q)`.
   Dado que `1 <= target <= 30 * p * q`, solo existen 30 candidatos posibles de la forma `x0 + k * p * q` (con `k` en `0..29`, o `1..30` si `x0 == 0`). El servidor concede exactamente 30 intentos en la opción `2`, por lo que probar todos garantiza obtener la bandera.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py`:

```python
#!/usr/bin/env python3
import socket
import sys

HOST = "ctf.openpandora.tech"
PORT = 18112


class Remote:
    def __init__(self, host: str, port: int) -> None:
        self.sock = socket.create_connection((host, port), timeout=15)
        self.buf = b""

    def recvline(self) -> str:
        while b"\n" not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise EOFError("Connection closed")
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return line.decode().strip()

    def recvuntil(self, marker: bytes) -> str:
        while marker not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise EOFError("Connection closed")
            self.buf += chunk
        idx = self.buf.index(marker) + len(marker)
        data, self.buf = self.buf[:idx], self.buf[idx:]
        return data.decode()

    def sendline(self, s: str) -> None:
        self.sock.sendall(s.encode() + b"\n")

    def close(self) -> None:
        self.sock.close()


def crt(r1: int, m1: int, r2: int, m2: int) -> int:
    """Resuelve x = r1 (mod m1), x = r2 (mod m2) para m1, m2 coprimos."""
    inv = pow(m1, -1, m2)
    k = ((r2 - r1) * inv) % m2
    return r1 + m1 * k


def solve() -> None:
    io = Remote(HOST, PORT)
    try:
        p = int(io.recvline())
        q = int(io.recvline())

        io.recvuntil(b">> ")
        io.sendline("1")
        io.recvuntil(b"Type your modulus here: ")
        io.sendline(str(p))
        rp = int(io.recvline())

        io.recvuntil(b">> ")
        io.sendline("1")
        io.recvuntil(b"Type your modulus here: ")
        io.sendline(str(q))
        rq = int(io.recvline())

        pq = p * q
        x0 = crt(rp, p, rq, q)

        io.recvuntil(b">> ")
        io.sendline("2")

        k_range = range(1, 31) if x0 == 0 else range(30)
        for k in k_range:
            candidate = x0 + k * pq
            io.recvuntil(b"Type your guess here: ")
            io.sendline(str(candidate))
            resp = io.recvline()
            if resp != "nope":
                print(f"Flag (k={k}): {resp}")
                return

        print("Failed to find flag")
        sys.exit(1)
    finally:
        io.close()


if __name__ == "__main__":
    solve()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_chinese_lazy_theorem_2_ffd9b026}`

## Lecciones aprendidas

- Cuando un oráculo modular restringe el tamaño máximo del módulo al mayor de los factores primos ($\max(p, q)$), consultar directamente módulo $p$ y módulo $q$ recupera toda la información posible vía CRT, reduciendo el espacio restante al cofactor pequeño ($30$).
