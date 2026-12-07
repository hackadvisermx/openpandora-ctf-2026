# 71 — Golem VM

**Categoría:** rev  
**Puntos:** 200  
**ID CTFd:** 89  

## Objetivo

Desensamblar e invertir el bytecode de la máquina virtual de pila definida en `golem.py` para recuperar la clave aceptada.

## Análisis paso a paso

1. En `golem.py`, la función `run(key)` interpreta el bytecode hexadecimal `PROG` sobre una pila `st` usando las siguientes instrucciones:
   - `0x10 <len>`: verifica `len(key) == <len>`. En `PROG`, los dos primeros bytes son `10 20`, lo que exige una entrada de `0x20 = 32` bytes.
   - `0x20 <idx>`: apila `key[idx]`.
   - `0x21 <imm>`: apila el inmediato de 1 byte `<imm>`.
   - `0x30`: extrae `b, a` y apila `a ^ b`.
   - `0x31`: extrae `b, a` y apila `(a + b) & 0xff`.
   - `0x40 <target>`: extrae el tope de la pila y actualiza `ok &= (val == target)`.
   - `0xff`: finaliza y devuelve `ok`.
2. A partir del offset 2 de `PROG` y hasta el terminador `0xff`, el programa consta de 32 bloques idénticos e independientes de 10 bytes cada uno:
   ```text
   20 <idx>   21 <c1>   30   21 <c2>   31   40 <target>
   ```
   Cada bloque comprueba la ecuación:
   $$((\text{key}[\text{idx}] \oplus c_1) + c_2) \bmod 256 = \text{target}$$
3. Despejando $\text{key}[\text{idx}]$ en orden inverso:
   $$\text{key}[\text{idx}] = ((\text{target} - c_2) \bmod 256) \oplus c_1$$
4. Evaluando los 32 bloques se reconstruyen los 32 caracteres de la flag.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
from golem import PROG, run

assert PROG[0] == 0x10 and PROG[-1] == 0xFF
n = PROG[1]
out = [0] * n

for i in range(2, len(PROG) - 1, 10):
    assert PROG[i] == 0x20 and PROG[i + 2] == 0x21 and PROG[i + 4] == 0x30
    assert PROG[i + 5] == 0x21 and PROG[i + 7] == 0x31 and PROG[i + 8] == 0x40
    idx, c1, c2, target = PROG[i + 1], PROG[i + 3], PROG[i + 6], PROG[i + 9]
    out[idx] = ((target - c2) & 0xFF) ^ c1

flag = bytes(out).decode("ascii")
assert run(flag.encode("ascii"))
print(flag)
EOF
```

Verificación directa con `golem.py`:

```bash
echo "HVM{g0l3m_runs_wh4t_y0u_f33d_1t}" | python3 golem.py
```

## Resultado

`HVM{g0l3m_runs_wh4t_y0u_f33d_1t}`

## Lecciones aprendidas

- En máquinas virtuales personalizadas pequeñas, identificar los bloques básicos repetitivos permite extraer los parámetros directamente del bytecode sin necesidad de fuerza bruta ni ejecución simbólica.
- Las operaciones aritméticas módulo $256$ (suma y XOR) son biyectivas por byte y se invierten exactamente en el orden opuesto al aplicado.
