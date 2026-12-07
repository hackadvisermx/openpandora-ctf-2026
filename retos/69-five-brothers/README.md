# 69 — Five Brothers

**Categoría:** crypto  
**Puntos:** 200  
**ID CTFd:** 3  

## Objetivo

Descifrar el mensaje RSA dirigido al cuarto hermano (`brother_4`) en `keys.txt` aprovechando una debilidad en la generación de los módulos compartidos.

## Análisis paso a paso

1. El archivo `keys.txt` contiene cinco módulos RSA (`brother_1` a `brother_5`), el exponente público común $e = 65537$ y el texto cifrado $c$ enviado a `brother_4`.
2. Cuando múltiples claves RSA se generan con entropía insuficiente o reutilizando primos, dos módulos distintos $n_i$ y $n_j$ pueden compartir un factor primo $p = \gcd(n_i, n_j) > 1$.
3. Al calcular el máximo común divisor por pares $\gcd(n_i, n_j)$ entre los cinco módulos, se encuentra que `brother_2` y `brother_4` comparten un factor primo no trivial $p = \gcd(n_2, n_4)$.
4. Conociendo $p$ que divide a $n_4$, se factoriza inmediatamente $n_4$ obteniendo $q = n_4 / p$.
5. A partir de $(p, q)$ se calcula $\varphi(n_4) = (p - 1)(q - 1)$, la clave privada $d \equiv e^{-1} \pmod{\varphi(n_4)}$ y el mensaje en claro $m \equiv c^d \pmod{n_4}$.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
import math
import re

with open("keys.txt", "r", encoding="utf-8") as f:
    txt = f.read()

ns = {int(k): int(v) for k, v in re.findall(r"brother_(\d+): n = (\d+)", txt)}
e = int(re.search(r"e = (\d+)", txt).group(1))
c = int(re.search(r"c = (\d+)", txt).group(1))

p = None
for idx, n in ns.items():
    if idx == 4:
        continue
    g = math.gcd(n, ns[4])
    if g > 1:
        print(f"Factor común encontrado entre brother_{idx} y brother_4")
        p = g
        break

assert p is not None
q = ns[4] // p
assert p * q == ns[4]

phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
m = pow(c, d, ns[4])
flag = m.to_bytes((m.bit_length() + 7) // 8, "big").decode("ascii")
print(flag)
EOF
```

## Resultado

`HVM{b0050dfcce8db36d73e52c08}`

## Lecciones aprendidas

- En RSA, el algoritmo de Euclides ($\gcd$) permite factorizar módulos que compartan un primo en tiempo polinómico, haciendo innecesaria cualquier factorización individual.
- Cada par de claves RSA debe generarse con primos independientes obtenidos de un CSPRNG adecuadamente sembrado.
