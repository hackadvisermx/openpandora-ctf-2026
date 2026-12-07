# 63 — McFlagChecker

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 57  

## Objetivo

Invertir el verificador de flags implementado como un datapack de Minecraft 1.20.4 (`chall.zip`) para recuperar la cadena de 40 caracteres aceptada.

## Análisis paso a paso

1. Al descomprimir `chall.zip` se obtiene `pack.mcmeta` y la carpeta `data/chall/functions/` con las funciones de comandos de Minecraft (`check_flag.mcfunction`, `reset.mcfunction`, `f5.mcfunction`, `f6.mcfunction`, entre otras).
2. En `check_flag.mcfunction`, el programa lee los 40 caracteres de entrada en marcadores de scoreboard y los somete a tres transformaciones secuenciales antes de compararlos con 40 valores constantes (`execute unless score Global Reg{i} matches {val} run scoreboard players set Global var4 0`):
   - **Etapa 1 (XOR con LCG):** Cada carácter se combina mediante XOR con un generador lineal congruencial de 8 bits: $s_{i} = (97 \cdot s_{i-1} + 129) \bmod 256$, partiendo de la semilla $s_0 = 106$.
   - **Etapa 2 (Exponenciación modular):** La función `f5` calcula $y_i = 6^{x_i} \bmod 251$. Dado que $251$ es primo y $6$ es una raíz primitiva módulo $251$ (genera los $250$ elementos no nulos de $\mathbb{Z}_{251}^*$), esta función es biyectiva sobre $\{0, \dots, 249\}$.
   - **Etapa 3 (Transformación lineal $\bmod 251$):** La función `f6` multiplica el vector resultante por una matriz $M \in \mathbb{Z}_{251}^{40 \times 40}$ almacenada en bloques de datos NBT dentro de `reset.mcfunction` (`data merge block {r} 0 {c} {RecordItem:{id:"minecraft:stone",Count:1b,tag:{Storage: {val}}}}`).
3. La inversión procede en orden inverso:
   1. Extraer el vector objetivo `target_vec` de `check_flag.mcfunction` y la matriz $M$ de `reset.mcfunction`.
   2. Resolver el sistema lineal $M \cdot \text{after\_f5} \equiv \text{target\_vec} \pmod{251}$ mediante eliminación gaussiana en $\mathbb{F}_{251}$.
   3. Construir la tabla de logaritmo discreto base $6$ módulo $251$ (solo 250 valores) para invertir `f5` y obtener `after_xor`.
   4. Regenerar la secuencia del LCG y aplicar XOR con `after_xor` para obtener los 40 bytes ASCII de la flag.

## Procedimiento reproducible

```bash
unzip -q chall.zip -d chall_unpacked
cd chall_unpacked
python3 - <<'EOF'
import re

with open("data/chall/functions/check_flag.mcfunction") as f:
    cf_text = f.read()

target = {}
for m in re.finditer(
    r"execute unless score Global Reg(\d+) matches (\d+) run scoreboard players set Global var4 0",
    cf_text,
):
    target[int(m.group(1))] = int(m.group(2))
target_vec = [target[i] for i in range(40)]

with open("data/chall/functions/reset.mcfunction") as f:
    reset_text = f.read()

M = [[0] * 40 for _ in range(40)]
for m in re.finditer(
    r'data merge block (\d+) 0 (\d+) \{RecordItem:\{id:"minecraft:stone",Count:1b,tag:\{Storage:\s*(\d+)\}\}\}',
    reset_text,
):
    r, c, val = int(m.group(1)), int(m.group(2)), int(m.group(3))
    M[r][c] = val

P = 251
aug = [M[r][:] + [target_vec[r] % P] for r in range(40)]
for col in range(40):
    pivot = next(r for r in range(col, 40) if aug[r][col] % P != 0)
    aug[col], aug[pivot] = aug[pivot], aug[col]
    inv = pow(aug[col][col], P - 2, P)
    for j in range(col, 41):
        aug[col][j] = (aug[col][j] * inv) % P
    for r in range(40):
        if r != col and aug[r][col] != 0:
            factor = aug[r][col]
            for j in range(col, 41):
                aug[r][j] = (aug[r][j] - factor * aug[col][j]) % P

after_f5 = [aug[i][40] for i in range(40)]

dlog = {}
cur = 1
for y in range(250):
    dlog[cur] = y
    cur = (cur * 6) % P

after_xor = [dlog[v] for v in after_f5]

s = 106
flag_bytes = []
for i in range(40):
    s = (s * 97 + 129) % 256
    flag_bytes.append(after_xor[i] ^ s)

print(bytes(flag_bytes).decode("ascii"))
EOF
```

## Resultado

`lactf{y4Y_th1s_fl4g_g1v3s_y0u_4_d14m0nd}`

## Lecciones aprendidas

- Incluso en entornos no convencionales como datapacks de Minecraft, las primitivas criptográficas clásicas (LCG, exponenciación modular en primos pequeños y álgebra lineal sobre $\mathbb{F}_p$) mantienen exactamente las mismas propiedades de invertibilidad.
- Cuando el módulo primo es pequeño ($p = 251$), el logaritmo discreto puede invertirse trivialmente mediante una tabla de búsqueda completa en tiempo $O(p)$.
