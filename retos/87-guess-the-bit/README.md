# 87 — Guess The Bit

- **Categoría:** `crypto`
- **Puntos:** `300`
- **ID CTFd:** `148`

## Objetivo

Analizar `guess-the-bit_chal.py` para distinguir correctamente en 150 rondas consecutivas si el valor `c` entregado por el servicio `ctf.openpandora.tech:18144` corresponde al bit secreto `0` o `1`.

## Análisis paso a paso

1. **Inspección de `guess-the-bit_chal.py`:**
   El servidor define un entero `n` de 2059 bits y `a = 6`. En cada una de las 150 rondas:
   - Elige un bit secreto `bit` $\in \{0, 1\}$ y un entero aleatorio `r = random.randrange(0, n)`.
   - Calcula `c = r**2` y, si `bit == 1`, multiplica `c *= 6`.

2. **Falta de reducción modular (`% n`):**
   El esquema imita un cifrado basado en residuos cuadráticos (como Goldwasser-Micali), pero **omite la reducción `% n`**, operando directamente en $\mathbb{Z}$:
   - Si `bit == 0`, $c = r^2$ es un cuadrado perfecto exacto en $\mathbb{Z}$.
   - Si `bit == 1`, $c = 6 r^2$. Como $6 = 2 \cdot 3$ es libre de cuadrados, para todo $r > 0$ los exponentes de $2$ y $3$ en $6 r^2$ son impares, por lo que $c$ nunca es un cuadrado perfecto.

3. **Distinguibilidad exacta:**
   En cada ronda basta comprobar `math.isqrt(c) ** 2 == c`. Si es verdadero, respondemos `0`; en caso contrario, `1`. Tras 150 aciertos seguidos, el servicio imprime la bandera.

## Procedimiento reproducible

1. Guardar y ejecutar el siguiente script (`solve.py`):

```python
#!/usr/bin/env python3
import math
import socket

HOST = "ctf.openpandora.tech"
PORT = 18144


def solve():
    with socket.create_connection((HOST, PORT), timeout=15) as sock:
        f = sock.makefile("rw", buffering=1)

        print(f.readline().strip())
        print(f.readline().strip())

        for _ in range(150):
            line = f.readline().strip()
            if not line.startswith("c ="):
                raise RuntimeError(f"Unexpected server output: {line!r}")

            c = int(line.split("=", 1)[1].strip())
            guess = 0 if math.isqrt(c) ** 2 == c else 1

            f.read(len("What is your guess? "))
            f.write(f"{guess}\n")
            f.flush()

        for line in f:
            print(line.strip())


if __name__ == "__main__":
    solve()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_guess_the_bit_9823cac0f703}`

## Lecciones aprendidas

- En criptografía asimétrica sobre $\mathbb{Z}/n\mathbb{Z}$, omitir la reducción modular destruye la indistinguibilidad computacional al exponer propiedades aritméticas triviales en $\mathbb{Z}$ (como ser o no un cuadrado perfecto mediante `isqrt`).
