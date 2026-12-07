# 66 — Kling Insert

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 90  

## Objetivo

Recuperar los parámetros del generador congruencial lineal (LCG) con módulo $m = 2^{31} - 1 = 2147483647$ a partir de `insert_log.txt` para predecir los siguientes estados y descifrar el payload hexadecimal.

## Análisis paso a paso

1. El archivo `insert_log.txt` proporciona seis salidas consecutivas (`frame 0` a `frame 5`) y un `payload` cifrado de 30 bytes en hexadecimal:
   - $x_0 = 797647942$
   - $x_1 = 431279835$
   - $x_2 = 1083537527$
   - $x_3 = 453072998$
   - $x_4 = 856715069$
   - $x_5 = 2038930754$
2. Un LCG sigue la recurrencia $x_{n+1} \equiv (a \cdot x_n + c) \pmod{m}$. Restando dos ecuaciones consecutivas se elimina $c$:
   $$x_2 - x_1 \equiv a \cdot (x_1 - x_0) \pmod{m}$$
3. Como $m = 2147483647$ es primo (primo de Mersenne $M_{31}$) y $x_1 - x_0 \not\equiv 0 \pmod m$, existe el inverso modular $(x_1 - x_0)^{-1} \bmod m$, lo que permite calcular directamente el multiplicador:
   $$a \equiv (x_2 - x_1) \cdot (x_1 - x_0)^{-1} \pmod{m} = 1537615554$$
4. Conociendo $a$, el incremento $c$ se obtiene de la primera transición:
   $$c \equiv x_1 - a \cdot x_0 \pmod{m} = 1634880300$$
5. Se verifica que $(a, c)$ reproduce exactamente $x_3, x_4, x_5$. Finalmente, se avanza el LCG 30 pasos a partir de $x_5$ y se aplica XOR entre cada byte del `payload` y `x & 0xff`.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
import re

with open("insert_log.txt", "r", encoding="utf-8") as f:
    txt = f.read()

frames = [int(x) for x in re.findall(r"frame \d+: (\d+)", txt)]
payload = bytes.fromhex(re.search(r"payload: ([0-9a-f]+)", txt).group(1))

m = 2**31 - 1
a = ((frames[2] - frames[1]) * pow(frames[1] - frames[0], -1, m)) % m
c = (frames[1] - a * frames[0]) % m

for i in range(len(frames) - 1):
    assert (a * frames[i] + c) % m == frames[i + 1]

x = frames[-1]
plain = []
for b in payload:
    x = (a * x + c) % m
    plain.append(b ^ (x & 0xFF))

print(f"a={a}, c={c}")
print(bytes(plain).decode("ascii"))
EOF
```

## Resultado

`HVM{n3xt_fr4m3_1s_pr3d1ct4bl3}`

## Lecciones aprendidas

- Un LCG con módulo conocido queda completamente determinado a partir de tres salidas consecutivas mediante aritmética modular elemental.
- Los generadores congruenciales lineales no son criptográficamente seguros y no deben utilizarse como flujo de cifrado (stream cipher).
