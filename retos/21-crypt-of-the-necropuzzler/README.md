# 21 — crypt-of-the-necropuzzler

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 43  

## Objetivo

Resolver el rompecabezas lógico sobre una cuadrícula de $7 \times 7$ implementado en `crypt-of-the-necropuzzler.py` para obtener el arreglo binario `g` que deriva la clave SHA-512 correcta y descifra la flag.

## Análisis paso a paso

1. **Lectura de `crypt-of-the-necropuzzler.py`:**
   El programa implementa un juego interactivo en terminal sobre un tablero de $7 \times 7$ (49 celdas) representado por dos listas:
   - `f`: máscara de celdas fijas en `1` (el usuario no puede modificarlas con `x`).
   - `n`: etiquetas numéricas en `{0, 1, 2, 3}` asociadas a cada celda.
   Al pulsar `c`, la función `t(a, b)` calcula las componentes conexas (4-direccional) de celdas con el mismo valor binario (`0` o `1`) en `g`. El tablero es válido si y solo si:
   - Para cada componente conexo $K$, la cantidad de celdas con etiqueta `1`, etiqueta `2` y etiqueta `3` dentro de $K$ pertenece a `{0, 2}`.

2. **Estructura de restricciones:**
   Al visualizar `f` (`#`) y `n` (`1`, `2`, `3`):
   ```text
   .1 .1 .  .  .  .  . 
   .  #1 .  .2 .  .  . 
   .  .  .3 #1 .  .  . 
   .  .  #1 .  #1 .  . 
   .  .  .  #1 .3 .  . 
   .  .1 .  .1 .  .1 . 
   .  .  #2 .2 #2 .  # 
   ```
   Se observa una fuerte concentración de celdas fijas y etiquetas en la mitad inferior (por ejemplo, `(6,2)=#2`, `(6,3)=.2`, `(6,4)=#2` obligan a que `(6,3)` sea `0`, y las cuatro `#1` alrededor de `(3,3)` obligan a que `(3,3)` sea `0`).

3. **Búsqueda por *backtracking* con ordenamiento inverso:**
   Si se recorre el tablero de arriba hacia abajo (`0..48`), las primeras filas tienen pocas restricciones y generan un árbol de búsqueda grande. En cambio, al asignar las celdas libres **de abajo hacia arriba** (`48..0`) y podar cualquier estado donde:
   - un componente **cerrado** (sin vecinos sin asignar) tenga una cuenta de etiqueta `1`, `2` o `3` distinta de `0` y `2`, o
   - un componente **abierto** supere `2` en alguna etiqueta no nula,
   el espacio de búsqueda colapsa a unos pocos miles de nodos (~0.06 segundos).

4. **Descifrado de la flag:**
   Con el vector `g` válido, `decrypt_flag(g)` calcula `hashlib.sha512(str(g).encode()).digest()` y aplica XOR con el texto cifrado hexadecimal incluido en el script.

## Procedimiento reproducible

Guarda el siguiente script como `solve.py` y ejecútalo con Python 3:

```python
import hashlib

f = [
    0, 0, 0, 0, 0, 0, 0,
    0, 1, 0, 0, 0, 0, 0,
    0, 0, 0, 1, 0, 0, 0,
    0, 0, 1, 0, 1, 0, 0,
    0, 0, 0, 1, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0,
    0, 0, 1, 0, 1, 0, 1,
]
n = [
    1, 1, 0, 0, 0, 0, 0,
    0, 1, 0, 2, 0, 0, 0,
    0, 0, 3, 1, 0, 0, 0,
    0, 0, 1, 0, 1, 0, 0,
    0, 0, 0, 1, 3, 0, 0,
    0, 1, 0, 1, 0, 1, 0,
    0, 0, 2, 2, 2, 0, 0,
]
ct = bytes.fromhex(
    "8b1e35ac3da64cb9db365e529ad8c9496388a4f499faf887386b4f6c43b616aa"
    "e990f17c1b1f34af514800275673e0f3c689c0998fc73c342f033aa7cc69d199"
)

grid = [1 if f[i] else None for i in range(49)]
nbrs = [[] for _ in range(49)]
for r in range(7):
    for c in range(7):
        u = r * 7 + c
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 7 and 0 <= nc < 7:
                nbrs[u].append(nr * 7 + nc)


def valid_partial() -> bool:
    visited = [False] * 49
    for start in range(49):
        if visited[start] or grid[start] is None:
            continue
        val = grid[start]
        stack = [start]
        visited[start] = True
        counts = [0, 0, 0, 0]
        open_comp = False
        while stack:
            u = stack.pop()
            counts[n[u]] += 1
            for v in nbrs[u]:
                if grid[v] is None:
                    open_comp = True
                elif not visited[v] and grid[v] == val:
                    visited[v] = True
                    stack.append(v)
        if not open_comp:
            if any(c not in (0, 2) for c in counts[1:]):
                return False
        else:
            if any(c > 2 for c in counts[1:]):
                return False
    return True


order = [i for i in reversed(range(49)) if not f[i]]


def solve(idx: int) -> bool:
    if idx == len(order):
        h = hashlib.sha512(str(grid).encode()).digest()
        flag = bytes(a ^ b for a, b in zip(h, ct))
        if b"lactf{" in flag:
            print("Solución g =", grid)
            print("Flag:", flag.decode())
            return True
        return False

    u = order[idx]
    for val in (0, 1):
        grid[u] = val
        if valid_partial() and solve(idx + 1):
            return True
    grid[u] = None
    return False


solve(0)
```

Ejecución:

```bash
python3 solve.py
```

## Resultado

`lactf{i_may_or_may_not_have_blatantly_stolen_a_taiji_puzzle_lol}`

## Lecciones aprendidas

- En algoritmos de *backtracking* sobre cuadrículas, el orden de asignación de variables cambia drásticamente el factor de ramificación: comenzar por la zona con mayor densidad de restricciones cierra componentes inválidos de inmediato.
- La poda temprana sobre componentes cerrados y abiertos permite resolver rompecabezas de tipo *Taiji* en milisegundos con Python puro.
