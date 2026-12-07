# 35 — universal

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 64  

## Objetivo

Recuperar la flag de 38 bytes validada por el archivo de bytecode Java `FlagChecker.class`.

## Análisis paso a paso

1. **Desensamblado del bytecode:**
   Al ejecutar `javap -c -p FlagChecker.class`, el método `main` lee una línea desde `System.in`, la convierte a UTF-8 (`getBytes`) y exige `arraylength == 38`.

2. **Estructura de las restricciones:**
   A continuación verifica 44 ecuaciones independientes sobre el arreglo de bytes `b[0..37]`, todas con la forma:
   $$((b[i] \oplus (b[j] \cdot 7)) \oplus (\sim b[k] + 13)) \mathbin{\&} 255 = \text{target}$$

3. **Linealidad bit a bit sobre $\mathbb{F}_2$:**
   Aunque la multiplicación por `7` y la suma `+ 13` introducen acarreos hacia los bits superiores, **el bit $m$-ésimo** de cada término solo depende linealmente de los bits $m$-ésimos de $b[i]$, $b[j]$ y $b[k]$ más un acarreo que queda completamente determinado por los bits inferiores $0, \dots, m-1$.
   Resolviendo iterativamente desde el bit menos significativo (`bit = 0`) hasta el más significativo (`bit = 7`) mediante eliminación gaussiana sobre $\mathbb{F}_2$, el sistema tiene rango completo (38) en cada bit y determina una solución única.

## Procedimiento reproducible

1. Inspeccionar el bytecode con `javap`:

```bash
javap -c -p FlagChecker.class | head -n 80
```

2. Ejecutar el siguiente script en Python, que extrae automáticamente las 44 ecuaciones de `javap -c -p` y resuelve el sistema bit a bit sobre $\mathbb{F}_2$:

```python
#!/usr/bin/env python3
import re
import subprocess

disasm = subprocess.check_output(["javap", "-c", "-p", "FlagChecker.class"], text=True)

pattern = re.compile(
    r"aload_3\s+\d+:\s+(?:bipush\s+(\d+)|iconst_(\d))\s+"
    r"\d+:\s+baload\s+"
    r"\d+:\s+aload_3\s+\d+:\s+(?:bipush\s+(\d+)|iconst_(\d))\s+"
    r"\d+:\s+baload\s+"
    r"\d+:\s+bipush\s+7\s+"
    r"\d+:\s+imul\s+"
    r"\d+:\s+ixor\s+"
    r"\d+:\s+aload_3\s+\d+:\s+(?:bipush\s+(\d+)|iconst_(\d))\s+"
    r"\d+:\s+baload\s+"
    r"\d+:\s+iconst_m1\s+"
    r"\d+:\s+ixor\s+"
    r"\d+:\s+bipush\s+13\s+"
    r"\d+:\s+iadd\s+"
    r"\d+:\s+ixor\s+"
    r"\d+:\s+sipush\s+255\s+"
    r"\d+:\s+iand\s+"
    r"\d+:\s+(?:sipush|bipush)\s+(\d+)\s+"
    r"\d+:\s+if_icmpne"
)

eqs = []
for m in pattern.finditer(disasm):
    i = int(m.group(1) or m.group(2))
    j = int(m.group(3) or m.group(4))
    k = int(m.group(5) or m.group(6))
    target = int(m.group(7))
    eqs.append((i, j, k, target))

b = [0] * 38
for bit in range(8):
    pivots = {}
    for i, j, k, target in eqs:
        carry = ((b[i] ^ (b[j] * 7) ^ (~b[k] + 13)) >> bit) & 1
        rhs = ((target >> bit) & 1) ^ carry
        mask = (1 << i) ^ (1 << j) ^ (1 << k)
        while mask:
            msb = mask.bit_length() - 1
            if msb in pivots:
                pm, pr = pivots[msb]
                mask ^= pm
                rhs ^= pr
            else:
                pivots[msb] = (mask, rhs)
                break

    sol = [0] * 38
    for v in range(38):
        pm, pr = pivots[v]
        for u in range(v):
            if (pm >> u) & 1:
                pr ^= sol[u]
        sol[v] = pr
        b[v] |= sol[v] << bit

print(bytes(b).decode())
```

## Resultado

`lactf{1_d0nt_see_3_b1ll10n_s0lv3s_y3t}`

## Lecciones aprendidas

- Las expresiones aritméticas modulares combinadas con XOR (ARX) suelen ser tratables bit a bit de LSB a MSB cuando el multiplicador es impar (como `7`) y no hay rotaciones hacia la derecha que mezclen bits altos hacia abajo.
- Parsear directamente la salida de `javap -c -p` permite automatizar la extracción de decenas de restricciones sin errores de transcripción manual.
