# 58 — very-hot

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 20  

## Objetivo

Factorizar el módulo RSA multiprimo definido en `src.py` y descifrar `ct` en `out.txt`.

## Análisis paso a paso

1. **Estructura del módulo $n$:** En `src.py`, el módulo se construye a partir de un primo $p$ de 384 bits tal que $p + 6$ y $p + 12$ también son primos:
   $$n = p(p + 6)(p + 12)$$
2. **Acotación de $p$ mediante raíz cúbica:** Como los tres factores están separados apenas por 6 y 12 unidades respecto a una magnitud de ~384 bits, se cumple $p < n^{1/3} < p + 12$, es decir, $p \approx \lfloor n^{1/3} \rfloor$.
3. **Búsqueda binaria exacta:** La función $f(x) = x(x + 6)(x + 12)$ es estrictamente creciente para $x > 0$. Por lo tanto, una búsqueda binaria entera encuentra exactamente $p$ en $O(\log n)$ iteraciones sin necesidad de algoritmos generales de factorización.
4. **Cálculo de $\varphi(n)$ y descifrado RSA:** Al ser $p$, $q = p + 6$ y $r = p + 12$ primos distintos, la función totiente de Euler es:
   $$\varphi(n) = (p - 1)(p + 5)(p + 11)$$
   Con $e = 65537$, se calcula $d \equiv e^{-1} \pmod{\varphi(n)}$ y $m \equiv ct^d \pmod n$.

## Procedimiento reproducible

El siguiente script lee `n`, `e` y `ct` directamente desde `out.txt`, halla $p$ por búsqueda binaria y descifra el mensaje:

```python
import math

params = {}
with open("out.txt", "r", encoding="utf-8") as f:
    for line in f:
        if ":" in line:
            k, v = line.split(":", 1)
            params[k.strip()] = int(v.strip())

n, e, ct = params["n"], params["e"], params["ct"]

lo, hi = 1, math.isqrt(n)
p = None
while lo <= hi:
    mid = (lo + hi) // 2
    val = mid * (mid + 6) * (mid + 12)
    if val == n:
        p = mid
        break
    elif val < n:
        lo = mid + 1
    else:
        hi = mid - 1

assert p is not None, "No se encontró p"
phi = (p - 1) * (p + 5) * (p + 11)
d = pow(e, -1, phi)
m = pow(ct, d, n)

flag = m.to_bytes((m.bit_length() + 7) // 8, "big").decode("ascii")
print("Flag:", flag)
```

## Resultado

`HVM{t00_h0t_t0_h4ndl3_tw1c3}`

## Lecciones aprendidas

- Elegir primos demasiado cercanos en RSA (ya sea $p, q$ con $|p - q|$ pequeño o progresiones aritméticas como $p, p+6, p+12$) reduce el problema de factorización a una aproximación elemental por raíces enteras o búsqueda binaria.
- En RSA multiprimo, cada factor primo independiente contribuye con $(p_i - 1)$ al cálculo de $\varphi(n)$.
