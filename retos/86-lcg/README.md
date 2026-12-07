# 86 — LCG

- **Categoría:** `crypto`
- **Puntos:** `300`
- **ID CTFd:** `136`

## Objetivo

Recuperar los parámetros ocultos $(m, c, \text{lcg\_n})$ de un generador congruencial lineal (LCG) a partir de su semilla y sus primeras 6 salidas en `dump.txt`, reproducir los 8 primos de 512 bits que forman el módulo RSA de `public.pem` y descifrar `flag.txt`.

## Análisis paso a paso

1. **Inspección de `generate.py`:**
   El generador avanza según $x_{i+1} = (x_i \cdot m + c) \bmod \text{lcg\_n}$ partiendo de un `seed` conocido ($x_0$) y vuelca $x_1, \dots, x_6$ en `dump.txt`. Después sigue avanzando el LCG para recoger 8 primos de 512 bits cuyo producto $n$ tenga como máximo 4096 bits, calcula $\varphi(n) = \prod (p_i - 1)$ y cifra la bandera con $e = 65537$ guardando el entero en *little-endian* en `flag.txt`.

2. **Recuperación del módulo $\text{lcg\_n}$:**
   Definimos las diferencias consecutivas $d_i = x_{i+1} - x_i$. Como $d_{i+1} \equiv m \cdot d_i \pmod{\text{lcg\_n}}$, se cumple:
   $$d_{i+2} \cdot d_i - d_{i+1}^2 \equiv 0 \pmod{\text{lcg\_n}}$$
   Calculando el máximo común divisor ($\gcd$) sobre varios valores consecutivos recuperamos exactamente el módulo de 512 bits `lcg_n`.

3. **Recuperación de $m$ y $c$:**
   Con $\gcd(d_0, \text{lcg\_n}) = 1$, calculamos $m = d_1 \cdot d_0^{-1} \bmod \text{lcg\_n}$ y luego $c = (x_1 - x_0 \cdot m) \bmod \text{lcg\_n}$.

4. **Reproducción de los primos y descifrado RSA:**
   Ejecutando el mismo bucle de selección de primos que `generate.py`, obtenemos los 8 primos exactos cuyo producto coincide con `n` de `public.pem` (4090 bits). Calculamos $d = e^{-1} \bmod \varphi(n)$ y desciframos `flag.txt`.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` junto a `dump.txt`, `public.pem` y `flag.txt`:

```python
#!/usr/bin/env python3
import base64
import math
from pathlib import Path


def is_prime(n: int, k: int = 25) -> bool:
    """Test de primalidad de Miller-Rabin."""
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small_primes:
        if n == p:
            return True
        if n % p == 0:
            return False

    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97):
        if a >= n:
            break
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def parse_rsa_pem(pem_path: Path) -> tuple[int, int]:
    """Extrae (n, e) de una clave pública RSA SubjectPublicKeyInfo PEM."""
    lines = [
        line.strip()
        for line in pem_path.read_text().splitlines()
        if line.strip() and not line.startswith("-----")
    ]
    der = base64.b64decode("".join(lines))

    def read_tlv(buf: bytes, pos: int) -> tuple[int, bytes, int]:
        tag = buf[pos]
        pos += 1
        length = buf[pos]
        pos += 1
        if length & 0x80:
            num_bytes = length & 0x7F
            length = int.from_bytes(buf[pos : pos + num_bytes], "big")
            pos += num_bytes
        return tag, buf[pos : pos + length], pos + length

    _, spki, _ = read_tlv(der, 0)
    _, _, pos = read_tlv(spki, 0)
    _, bit_string, _ = read_tlv(spki, pos)
    _, rsa_seq, _ = read_tlv(bit_string[1:], 0)
    _, n_bytes, pos = read_tlv(rsa_seq, 0)
    _, e_bytes, _ = read_tlv(rsa_seq, pos)
    return int.from_bytes(n_bytes, "big"), int.from_bytes(e_bytes, "big")


def recover_lcg_params(states: list[int]) -> tuple[int, int, int]:
    """Recupera (m, c, lcg_n) a partir de estados consecutivos del LCG."""
    diffs = [states[i + 1] - states[i] for i in range(len(states) - 1)]
    zeroes = [
        diffs[i + 2] * diffs[i] - diffs[i + 1] ** 2
        for i in range(len(diffs) - 2)
    ]
    lcg_n = math.gcd(*zeroes)

    for i in range(len(diffs) - 1):
        if math.gcd(diffs[i], lcg_n) == 1:
            m = (diffs[i + 1] * pow(diffs[i], -1, lcg_n)) % lcg_n
            break
    else:
        raise ValueError("Could not find invertible difference mod lcg_n")

    c = (states[1] - states[0] * m) % lcg_n

    for i in range(len(states) - 1):
        assert (states[i] * m + c) % lcg_n == states[i + 1]

    return m, c, lcg_n


def main() -> None:
    base_dir = Path(__file__).resolve().parent

    seed = 211286818345627549183608678726370412218029639873054513839005340650674982169404937862395980568550063504804783328450267566224937880641772833325018028629959635
    dumped = [
        int(line.strip())
        for line in (base_dir / "dump.txt").read_text().splitlines()
        if line.strip()
    ]
    states = [seed] + dumped

    m, c, lcg_n = recover_lcg_params(states)
    pub_n, e = parse_rsa_pem(base_dir / "public.pem")

    state = seed
    while True:
        primes_arr = []
        primes_n = 1
        for _ in range(8):
            while True:
                state = (state * m + c) % lcg_n
                if state.bit_length() == 512 and is_prime(state):
                    primes_arr.append(state)
                    primes_n *= state
                    break
        if primes_n.bit_length() <= 4096:
            break

    assert primes_n == pub_n

    phi = 1
    for p in primes_arr:
        phi *= (p - 1)

    d = pow(e, -1, phi)
    enc_int = int.from_bytes((base_dir / "flag.txt").read_bytes(), "little")
    pt_int = pow(enc_int, d, pub_n)
    flag_bytes = pt_int.to_bytes((pt_int.bit_length() + 7) // 8, "big")
    print(flag_bytes.decode())


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_lcg_2d9e1546dc01}`

## Lecciones aprendidas

- Un LCG estándar es completamente predecible con apenas unos pocos valores consecutivos de salida, incluso si su módulo, multiplicador e incremento son secretos.
- Nunca debe usarse un generador lineal no criptográfico para generar primos RSA.
