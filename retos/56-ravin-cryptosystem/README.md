# 56 — ravin-cryptosystem

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 18  

## Objetivo

Recuperar la flag cifrada por `ravin.py` en `output.txt`.

## Análisis paso a paso

1. **Error en la exponenciación modular (`fastpow`):** En `ravin.py`, la función `fastpow(b, p, mod)` implementa incorrectamente la exponenciación binaria:
   ```python
   while p:
       p >>= 1
       b = (b*b)%mod
       if p&1:
           a = (a*b)%mod
   ```
   El desplazamiento `p >>= 1` y el cuadrado `b = (b*b)%mod` ocurren *antes* de comprobar `p & 1`. Para $e = 65537 = 2^{16} + 1$ (`0b10000000000000001`):
   - Se omite el bit menos significativo inicial (`1`), por lo que la base original `m` nunca se multiplica en `a`.
   - Tras 16 desplazamientos, `p` vale `1` y `b` vale $m^{2^{16}} \bmod n$, momento en que `p & 1` es verdadero y se asigna $a = m^{2^{16}} \bmod n$.
   Por tanto, en lugar de $m^{65537} \bmod n$, el programa calcula realmente:
   $$c \equiv m^{2^{16}} \pmod n$$
2. **Factorización del módulo $n$:** El módulo $n$ es producto de dos primos de 100 bits ($\approx 200$ bits en total, 60 dígitos decimales), suficientemente pequeño para factorizarse con herramientas estándar (ECM/SIQS como `yafu`, `msieve`, `sympy.factorint` o consultando FactorDB):
   - $p = 861346721469213227608792923571$
   - $q = 1157379696919172022755244871343$
   Además, ambos cumplen $p \equiv q \equiv 3 \pmod 4$.
3. **16 raíces cuadradas iteradas y Teorema Chino del Resto (CRT):** Como $c \equiv m^{2^{16}} \pmod n$, invertir el cifrado equivale a extraer 16 raíces cuadradas sucesivas módulo $p$ y módulo $q$. Al ser $p \equiv 3 \pmod 4$, las raíces cuadradas de un residuo cuadrático $x \pmod p$ se calculan directamente como:
   $$r \equiv \pm x^{(p + 1) / 4} \pmod p$$
   Solo una de cada dos ramas tiene raíz cuadrada en la siguiente iteración (criterio de Euler: $(r \cdot r) \bmod p = x \bmod p$), por lo que el árbol de candidatos se mantiene acotado. Finalmente, combinando las raíces supervivientes módulo $p$ y módulo $q$ mediante el CRT se recupera $m$ y se filtra por el prefijo `lactf{`.

## Procedimiento reproducible

```python
n = 996905207436360486995498787817606430974884117659908727125853
c = 375444934674551374382922129125976726571564022585495344128269

# Factores primos de n (200 bits, p ≡ q ≡ 3 mod 4)
p = 861346721469213227608792923571
q = 1157379696919172022755244871343
assert p * q == n

def sqrt_mod_3mod4(a, prime):
    r = pow(a, (prime + 1) // 4, prime)
    if (r * r) % prime != a % prime:
        return []
    return [r, (-r) % prime]

rp = {c % p}
rq = {c % q}
for _ in range(16):
    rp = {r for x in rp for r in sqrt_mod_3mod4(x, p)}
    rq = {r for x in rq for r in sqrt_mod_3mod4(x, q)}

inv_p = pow(p, -1, q)
for a in rp:
    for b in rq:
        m = (a + p * ((b - a) * inv_p % q)) % n
        bs = m.to_bytes((m.bit_length() + 7) // 8, "big")
        if b"lactf{" in bs:
            print("Flag:", bs.decode("ascii"))
```

## Resultado

`lactf{g@rbl3d_r6v1ng5}`

## Lecciones aprendidas

- Un error de orden en el bucle de exponenciación binaria transforma RSA en un esquema tipo Rabin iterado ($m^{2^k} \bmod n$), donde la inversión requiere factorizar $n$ y extraer raíces cuadradas modulares.
- Los módulos RSA de 200 bits son factorizables en segundos mediante ECM/SIQS o bases de datos públicas de factorización.
