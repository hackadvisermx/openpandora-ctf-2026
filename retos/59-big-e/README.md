# 59 — big e

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 21  

## Objetivo

Recuperar el mensaje cifrado dos veces bajo el mismo módulo RSA $n$ con dos exponentes coprimos $e_1$ y $e_2$ en `chall.py`.

## Análisis paso a paso

1. **Reutilización de módulo (Common Modulus Attack):** En `chall.py`, el mismo texto en claro $m$ (`pt`) se cifra con el mismo módulo $n = p \cdot q$ utilizando dos exponentes públicos primos de 16 bits distintos:
   $$c_1 \equiv m^{e_1} \pmod n, \qquad c_2 \equiv m^{e_2} \pmod n$$
   con $e_1 = 51487$ y $e_2 = 36683$.
2. **Identidad de Bézout:** Dado que $\gcd(e_1, e_2) = 1$, el algoritmo extendido de Euclides calcula enteros $a, b \in \mathbb{Z}$ tales que:
   $$a \cdot e_1 + b \cdot e_2 = 1$$
3. **Recuperación de $m$ sin factorizar $n$:** Elevando $c_1$ a $a$ y $c_2$ a $b$ módulo $n$ (usando inverso modular cuando el coeficiente es negativo, dado que `pow(c, neg, n)` en Python 3.8+ lo calcula automáticamente):
   $$c_1^a \cdot c_2^b \equiv m^{a e_1 + b e_2} \equiv m^1 \equiv m \pmod n$$

## Procedimiento reproducible

El siguiente script parsea los valores comentados en `chall.py` y ejecuta el ataque de módulo común:

```python
import re

with open("chall.py", "r", encoding="utf-8") as f:
    src = f.read()

vals = {}
for name in ("ct_1", "ct_2", "e_1", "e_2", "n"):
    match = re.search(rf"#\s*{name}\s*=\s*(\d+)", src)
    vals[name] = int(match.group(1))

def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

g, a, b = egcd(vals["e_1"], vals["e_2"])
assert g == 1

n = vals["n"]
m = (pow(vals["ct_1"], a, n) * pow(vals["ct_2"], b, n)) % n
flag = m.to_bytes((m.bit_length() + 7) // 8, "big").decode("ascii")
print("Flag:", flag)
```

## Resultado

`HVM{b1g_3_sm4ll_d_s3nd_h3lp}`

## Lecciones aprendidas

- Nunca debe reutilizarse el mismo módulo RSA $n$ para cifrar el mismo mensaje con múltiples exponentes públicos coprimos; un atacante no necesita conocer $\varphi(n)$ ni factorizar $n$ para recuperar $m$.
- Además de evitar la reutilización de módulos, el uso de esquemas de relleno aleatorio como RSA-OAEP impide que dos cifrados del mismo mensaje compartan relación algebraica directa.
