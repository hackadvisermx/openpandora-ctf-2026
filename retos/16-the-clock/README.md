# 16 — the-clock

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 33  

## Objetivo

Recuperar el secreto compartido en un intercambio de claves tipo Diffie-Hellman sobre el grupo del reloj $x^2 + y^2 \equiv 1 \pmod p$ (a partir de `chall.py` y `output.txt`) y descifrar la flag cifrada con AES-128-ECB.

## Análisis paso a paso

1. **Inspección de `chall.py` y `output.txt`:**
   El script define la ley de grupo del círculo unitario (o grupo del reloj) sobre $\mathbb{F}_p$:
   $$(x_1, y_1) + (x_2, y_2) = (x_1 y_2 + y_1 x_2 \bmod p,\; y_1 y_2 - x_1 x_2 \bmod p)$$
   con identidad $(0, 1)$ y punto base `base_point` $= (x_G, y_G)$. En `chall.py`, el valor de $p$ fue omitido (`p = `), pero `output.txt` entrega las claves públicas de Alice $(x_A, y_A)$, de Bob $(x_B, y_B)$ y el texto cifrado `Encrypted flag`.

2. **Recuperación del módulo primo $p$:**
   Todo punto $(x, y)$ del grupo satisface $x^2 + y^2 \equiv 1 \pmod p$, es decir, $p \mid (x^2 + y^2 - 1)$. Al conocer tres puntos válidos ($G$, $A$ y $B$), podemos recuperar $p$ calculando el máximo común divisor:
   $$p = \gcd(x_G^2 + y_G^2 - 1,\; x_A^2 + y_A^2 - 1,\; x_B^2 + y_B^2 - 1)$$
   El resultado es un primo de 256 bits que cumple $p \equiv 3 \pmod 4$.

3. **Orden del grupo y factorización:**
   Para el grupo del reloj módulo un primo impar $p$, el orden es $p - 1$ si $p \equiv 1 \pmod 4$ y $p + 1$ si $p \equiv 3 \pmod 4$ (análogo a la norma unitaria en $\mathbb{F}_{p^2}^\times$). Como aquí $p \equiv 3 \pmod 4$, el orden es $n = p + 1$.
   Al factorizar $p + 1$, se observa que es completamente suave (*smooth*):
   $$p + 1 = 2^2 \cdot 39623 \cdot 41849 \cdot 42773 \cdot 46511 \cdot 47951 \cdot 50587 \cdot 50741 \cdot 51971 \cdot 54983 \cdot 55511 \cdot 56377 \cdot 58733 \cdot 61843 \cdot 63391 \cdot 63839 \cdot 64489$$
   Todos los factores primos son $\le 64489$ (16 bits).

4. **Ataque de logaritmo discreto (Pohlig-Hellman + BSGS):**
   Dado que $n = p + 1$ se factoriza en primos pequeños, el algoritmo de **Pohlig-Hellman** reduce el logaritmo discreto en el grupo de orden $n$ a logaritmos discretos independientes en cada subgrupo de orden primo $q_i$ (con $q_i \le 64489$). Cada subproblema se resuelve en $\mathcal{O}(\sqrt{q_i})$ pasos mediante **Baby-Step Giant-Step (BSGS)** (aprovechando que el inverso de $(x, y)$ es $(-x \bmod p, y)$) y luego se combinan los residuos con el **Teorema Chino del Resto (CRT)** para recuperar `alice_secret` módulo $p + 1$.

5. **Derivación de clave y descifrado AES-ECB:**
   Con `alice_secret` y `bob_public`, se calcula `shared_secret = scalarmult(bob_public, alice_secret)`. La clave AES es `md5(f"{S[0]},{S[1]}".encode()).digest()`, con la cual se descifra el bloque AES-128-ECB y se elimina el padding PKCS#7.

## Procedimiento reproducible

Guarda el siguiente script como `solve.py` en el mismo directorio que `output.txt` (o ejecuta directamente con `uv` y `pycryptodome`):

```python
import math
from hashlib import md5
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# Datos extraídos de chall.py y output.txt
Gx = 13187661168110324954294058945757101408527953727379258599969622948218380874617
Gy = 5650730937120921351586377003219139165467571376033493483369229779706160055207
Ax = 13109366899209289301676180036151662757744653412475893615415990437597518621948
Ay = 5214723011482927364940019305510447986283757364508376959496938374504175747801
Bx = 1970812974353385315040605739189121087177682987805959975185933521200533840941
By = 12973039444480670818762166333866292061530850590498312261363790018126209960024
ct = bytes.fromhex("d345a465538e3babd495cd89b43a224ac93614e987dfb4a6d3196e2d0b3b57d9")

# 1. Recuperar p usando la ecuación del círculo x^2 + y^2 ≡ 1 (mod p)
p = math.gcd(Gx * Gx + Gy * Gy - 1, math.gcd(Ax * Ax + Ay * Ay - 1, Bx * Bx + By * By - 1))
assert p % 4 == 3
n = p + 1

# 2. Factorizar n = p + 1 por división de prueba
factors = {}
d = 2
temp = n
while d * d <= temp:
    while temp % d == 0:
        factors[d] = factors.get(d, 0) + 1
        temp //= d
    d += 1 if d == 2 else 2
if temp > 1:
    factors[temp] = factors.get(temp, 0) + 1


def clockadd(P1, P2):
    x1, y1 = P1
    x2, y2 = P2
    return ((x1 * y2 + y1 * x2) % p, (y1 * y2 - x1 * x2) % p)


def scalarmult(P, k):
    R = (0, 1)
    Q = P
    while k > 0:
        if k & 1:
            R = clockadd(R, Q)
        Q = clockadd(Q, Q)
        k >>= 1
    return R


def bsgs(G, H, order):
    m = math.isqrt(order) + 1
    table = {}
    cur = (0, 1)
    for j in range(m):
        table[cur] = j
        cur = clockadd(cur, G)
    mG = scalarmult(G, m)
    inv_mG = ((-mG[0]) % p, mG[1])
    cur = H
    for i in range(m + 1):
        if cur in table:
            return i * m + table[cur]
        cur = clockadd(cur, inv_mG)
    raise ValueError("Logaritmo discreto no encontrado")


def pohlig_hellman(G, H, order, factor_dict):
    rems, mods = [], []
    for q, e in factor_dict.items():
        qe = q ** e
        G_q = scalarmult(G, order // q)
        x_i = 0
        for k in range(e):
            neg_xG = scalarmult(((-G[0]) % p, G[1]), x_i)
            H_k = scalarmult(clockadd(H, neg_xG), order // (q ** (k + 1)))
            d_k = bsgs(G_q, H_k, q)
            x_i += d_k * (q ** k)
        rems.append(x_i)
        mods.append(qe)

    M = 1
    for m in mods:
        M *= m
    x = 0
    for r, m in zip(rems, mods):
        Mi = M // m
        x = (x + r * Mi * pow(Mi, -1, m)) % M
    return x


alice_secret = pohlig_hellman((Gx, Gy), (Ax, Ay), n, factors)
shared = scalarmult((Bx, By), alice_secret)
key = md5(f"{shared[0]},{shared[1]}".encode()).digest()
flag = unpad(AES.new(key, AES.MODE_ECB).decrypt(ct), 16).decode()
print("p =", p)
print("FLAG =", flag)
```

Ejecución:

```bash
uv run --with pycryptodome python3 solve.py
```

## Resultado

`lactf{t1m3_c0m3s_f4r_u_4all}`

## Lecciones aprendidas

- Ocultar el módulo $p$ en un esquema sobre una curva o grupo algebraico no aporta seguridad si se publican puntos que satisfacen una ecuación polinómica conocida: el $\gcd$ de las ecuaciones evaluadas revela $p$ de forma inmediata.
- La seguridad del problema del logaritmo discreto depende de que el orden del grupo tenga al menos un factor primo grande. Un orden suave ($p + 1$ con factores $\le 16$ bits) vuelve trivial el ataque mediante Pohlig-Hellman y BSGS.
