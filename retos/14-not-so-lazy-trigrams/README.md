# 14 — not-so-lazy-trigrams

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 31  
**Archivo(s):** `chall.py`, `ct.txt`

## Objetivo

Descifrar `ct.txt`, generado mediante una sustitución por trigramas construida como el producto cartesiano de tres permutaciones independientes (`shufflei`, `shufflej`, `shufflek`).

## Análisis paso a paso

1. **Descomposición del cifrado de trigramas:** en `chall.py`, la tabla `sub_trigrams` se define como:
   ```python
   sub_trigrams = [chr(i)+chr(j)+chr(k) for i in shufflei for j in shufflej for k in shufflek]
   ```
   Esto implica que las tres posiciones de cada trigrama **no interactúan entre sí**:
   - La letra en posición `idx % 3 == 0` se cifra únicamente con `shufflei`.
   - La letra en posición `idx % 3 == 1` se cifra únicamente con `shufflej`.
   - La letra en posición `idx % 3 == 2` se cifra únicamente con `shufflek`.
   Por tanto, el cifrado equivale a **tres sustituciones monoalfabéticas independientes** aplicadas en paralelo (como un Vigenère con alfabetos aleatorios de periodo 3).
2. **Conservación de puntuación:** la función `formatter` elimina los espacios pero conserva intactos signos como `.`, `,`, `-`, `'`, `(`, `)`, `{`, `_`, `}`, lo que facilita identificar límites de palabras y la ubicación exacta de la flag al final de `ct.txt`.
3. **Ataque por crib inicial:** al final de `ct.txt` aparece `zjlel{...}` comenzando en el índice alfabético `1245` (`1245 % 3 == 0`). Emparejando `zjlel` con `lactf` se fijan cinco correspondencias exactas:
   - Posición `0`: `z` $\rightarrow$ `l`, `e` $\rightarrow$ `t`
   - Posición `1`: `j` $\rightarrow$ `a`, `l` $\rightarrow$ `f`
   - Posición `2`: `l` $\rightarrow$ `c`
4. **Optimización mediante *simulated annealing* / *hill-climbing*:** fijando las correspondencias del crib, se optimizan las tres permutaciones de 26 letras maximizando la log-verosimilitud de bigramas del inglés (por ejemplo, construida a partir de `/usr/share/dict/words`). Con ello se recupera el artículo en inglés y la flag casi íntegramente, ajustando si hiciera falta algún carácter poco frecuente (`z`, `w`, `m`, `k`) por contexto.

## Procedimiento reproducible

Ejecutar el siguiente script en Python (utiliza `/usr/share/dict/words` disponible en macOS/Linux) sobre `ct.txt`:

```bash
python3 - <<'EOF'
import math
import random
from collections import Counter

with open("ct.txt", "r", encoding="utf-8") as f:
    ct = f.read().strip()

alpha = [c for c in ct if c.isalpha()]
alpha_idx = [ord(c) - 97 for c in alpha]
n = len(alpha)

# Posición del crib zjlel{ -> lactf{
start = sum(1 for c in ct[:ct.index("zjlel{")] if c.isalpha())
fixed = {0: {}, 1: {}, 2: {}}
for k, (cc, pc) in enumerate(zip("zjlel", "lactf")):
    fixed[(start + k) % 3][ord(cc) - 97] = ord(pc) - 97

# Tabla de log-probabilidades de bigramas en inglés
bg = Counter()
with open("/usr/share/dict/words", "r", encoding="utf-8") as dw:
    for w in dw:
        w = w.strip().lower()
        if w.isalpha() and len(w) >= 2:
            for a, b in zip(w, w[1:]):
                bg[a + b] += 1

tot = sum(bg.values()) + 26 * 26
log_bg = [[math.log((bg[chr(97 + i) + chr(97 + j)] + 1) / tot) for j in range(26)] for i in range(26)]

def make_perm(slot):
    p = [-1] * 26
    used = set(fixed[slot].values())
    for k, v in fixed[slot].items():
        p[k] = v
    rem = [x for x in range(26) if x not in used]
    random.shuffle(rem)
    it = iter(rem)
    for i in range(26):
        if p[i] == -1:
            p[i] = next(it)
    return p

def score(pt_idx):
    return sum(log_bg[pt_idx[i]][pt_idx[i + 1]] for i in range(len(pt_idx) - 1))

random.seed(42)
best_score = -1e18
best_perms = None
free_keys = [[i for i in range(26) if i not in fixed[s]] for s in range(3)]

for _ in range(10):
    perms = [make_perm(0), make_perm(1), make_perm(2)]
    pt_idx = [perms[i % 3][alpha_idx[i]] for i in range(n)]
    cur = score(pt_idx)
    for step in range(8000):
        slot = step % 3
        a, b = random.sample(free_keys[slot], 2)
        perms[slot][a], perms[slot][b] = perms[slot][b], perms[slot][a]
        new_pt = [perms[i % 3][alpha_idx[i]] for i in range(n)]
        ns = score(new_pt)
        temp = max(0.05, 2.0 * (1.0 - step / 8000))
        if ns > cur or random.random() < math.exp((ns - cur) / temp):
            cur, pt_idx = ns, new_pt
        else:
            perms[slot][a], perms[slot][b] = perms[slot][b], perms[slot][a]
    if cur > best_score:
        best_score = cur
        best_perms = [list(p) for p in perms]

out, idx = [], 0
for c in ct:
    if c.isalpha():
        out.append(chr(97 + best_perms[idx % 3][ord(c) - 97]))
        idx += 1
    else:
        out.append(c)

print("".join(out)[-120:])
EOF
```

## Resultado

`lactf{still_too_lazy_to_write_a_plaintext_so_heres_a_random_wikipedia_article}`

## Lecciones aprendidas

- Construir una sustitución por trigramas como producto cartesiano de tres permutaciones independientes no logra difusión entre posiciones: reduce el espacio efectivo de $26^3!$ a apenas $3 \times 26!$, haciéndolo vulnerable al análisis estadístico por separado en cada residuo módulo 3.
- Los algoritmos de optimización estocástica (*simulated annealing* / *hill-climbing*) guiados por frecuencias de bigramas o trigramas resuelven rápidamente sustituciones polialfabéticas de periodo pequeño cuando se dispone de suficiente texto cifrado (~1300 caracteres).
