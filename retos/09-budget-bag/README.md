# 09 — budget-bag

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 26  

## Objetivo

Recuperar `flag` a partir de una suma ponderada de puntos sobre una curva elíptica `DollarStore()` cuyos parámetros $(a, b)$ no se proporcionan explícitamente.

## Análisis paso a paso

1. **Recuperación de los parámetros de Weierstrass:** dados dos puntos conocidos $(x_1, y_1)$ y $(x_2, y_2)$ sobre la curva $y^2 \equiv x^3 + ax + b \pmod p$, se restan ambas ecuaciones para despejar $a$ y luego $b$:
   $$a = \frac{y_1^2 - y_2^2 - (x_1^3 - x_2^3)}{x_1 - x_2} \bmod p = 0, \qquad b = y_1^2 - x_1^3 - a x_1 \bmod p = 0$$
2. **Detección de singularidad (cúspide):** al obtener $a = 0$ y $b = 0$, el discriminante $\Delta = -16(4a^3 + 27b^2) \equiv 0 \pmod p$, por lo que la curva es singular con una cúspide en el origen:
   $$y^2 \equiv x^3 \pmod p$$
3. **Isomorfismo al grupo aditivo $(\mathbb{F}_p, +)$:** para una curva cúspide $y^2 \equiv x^3 \pmod p$, el mapeo $\phi(x, y) = \frac{x}{y} \bmod p$ define un homomorfismo de grupos hacia $(\mathbb{F}_p, +)$:
   $$\phi(P + Q) \equiv \phi(P) + \phi(Q) \pmod p$$
   Esto transforma la combinación lineal de puntos $\sum_{i=0}^{16} c_i P_i = S$ en una única congruencia lineal modular (problema tipo *subset-sum* / mochila modular):
   $$\sum_{i=0}^{16} c_i u_i \equiv u_s \pmod p$$
   donde $u_i = \phi(P_i)$, $u_s = \phi(S)$ y cada coeficiente $c_i < 1024$ (10 bits).
4. **Resolución mediante reducción de retículos (LLL):** dado que los coeficientes $c_i$ son muy pequeños en comparación con el módulo $p$, se construye una base de retículo que codifica la ecuación modular y los límites de $c_i$. Aplicando el algoritmo LLL (utilizando aritmética de alta precisión, por ejemplo `Decimal` con 120 dígitos, si no se dispone de SageMath), el vector más corto revela directamente $(c_0, \dots, c_{16})$. Finalmente, cada carácter se recupera mediante `c_i & 0xff`.

## Procedimiento reproducible

El siguiente esquema en Python (con `decimal` a 120 dígitos de precisión para Gram-Schmidt/LLL sin SageMath) muestra la reducción exacta una vez cargados `p`, los puntos `P_i` y el punto suma `S` del reto:

```python
from decimal import Decimal, getcontext

getcontext().prec = 120

def phi(pt, p):
    x, y = pt
    return (x * pow(y, -1, p)) % p

def recover_ab(p1, p2, p):
    x1, y1 = p1
    x2, y2 = p2
    a = ((y1 * y1 - y2 * y2) - (pow(x1, 3, p) - pow(x2, 3, p))) * pow(x1 - x2, -1, p) % p
    b = (y1 * y1 - pow(x1, 3, p) - a * x1) % p
    return a, b

# Con u = [phi(P_i, p) for P_i in points] y u_s = phi(S, p):
# Construir la matriz (n+2) x (n+2) con escala W y aplicar LLL
# para obtener el vector corto (c_0, ..., c_16, -1, 0) y decodificar:
# flag = "".join(chr(c & 0xff) for c in coeffs)
```

## Resultado

`lactf{im_w4y_t00_br0k3!}`

## Lecciones aprendidas

- Validar que una curva elíptica sea no singular ($\Delta \not\equiv 0 \pmod p$) es obligatorio antes de usarla criptográficamente; una curva cúspide ($y^2 = x^3$) colapsa el problema del logaritmo discreto a aritmética elemental en $(\mathbb{F}_p, +)$.
- Cuando los coeficientes de una suma modular son pequeños ($c_i < 2^{10}$), la reducción de retículos (LLL) resuelve eficientemente la instancia de mochila modular.
