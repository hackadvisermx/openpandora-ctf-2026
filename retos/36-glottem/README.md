# 36 — glottem

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 66  

## Objetivo

Recuperar la flag válida para el script políglota `sh` / `node` / `python3` llamado `glottem`.

## Análisis paso a paso

1. **Estructura del políglota:**
   Al leer `glottem`, el encabezado `sh` solicita la flag y ejecuta:
   ```sh
   node $0 "$flag" && python3 $0 "$flag" && echo correct || echo incorrect
   ```
   Gracias a comentarios multilínea combinados (`"""`, `/* ... */`, `#`), el mismo archivo es interpretado de forma distinta por Node.js y por Python 3.

2. **Restricción en Node.js:**
   Calcula un hash polinomial sobre toda la cadena `s`:
   ```js
   d = (d * 31 + s.charCodeAt(i)) % 93097
   ```
   y exige que al finalizar `d == 61343`.

3. **Restricción en Python 3:**
   Define `alpha = "abcdefghijklmnopqrstuvwxyz_"` (27 caracteres) y una tabla tridimensional `e` de `26` capas de tamaño `27 × 27`. Para `i` en `range(6, len(s) - 2)`, acumula:
   ```python
   d += e[i - 6][alpha.index(s[i])][alpha.index(s[i + 1])]
   ```
   y exige `d == 260`. Dado que `e` tiene `26` capas y el valor mínimo en cada capa es `10`, la suma `260 = 26 * 10` solo puede alcanzarse si **todas** las transiciones consecutivas tienen peso `10` y la longitud total es `34` (`lactf{` + 27 caracteres + `}`).

4. **Búsqueda exacta:**
   Explorando todos los caminos de longitud 27 en `e` restringidos exclusivamente a aristas de peso `10`, se obtienen `42436` candidatos. Al filtrar por el hash polinomial de Node.js (`d == 61343`), únicamente sobrevive una cadena.

## Procedimiento reproducible

1. Inspeccionar las primeras y últimas líneas de `glottem`:

```bash
head -n 10 glottem
tail -n 10 glottem
```

2. Ejecutar el siguiente script en Python para cargar `e` y `alpha` desde `glottem`, enumerar los caminos de coste mínimo `10` por capa y filtrar por el hash `61343`:

```python
#!/usr/bin/env python3
with open("glottem", "r") as f:
    lines = f.read().splitlines()

ns = {}
exec(lines[9], ns)   # tabla e
exec(lines[10], ns)  # alpha
e = ns["e"]
alpha = ns["alpha"]

paths = [[c] for c in range(len(alpha))]
for layer in e:
    nxt = []
    for p in paths:
        u = p[-1]
        for v, w in enumerate(layer[u]):
            if w == 10:
                nxt.append(p + [v])
    paths = nxt

def node_hash(s: str) -> int:
    d = 0
    for ch in s:
        d = (d * 31 + ord(ch)) % 93097
    return d

for p in paths:
    cand = "lactf{" + "".join(alpha[i] for i in p) + "}"
    if node_hash(cand) == 61343:
        print(cand)
```

## Resultado

`lactf{solve_one_get_two_free_deal}`

## Lecciones aprendidas

- En problemas de optimización sobre autómatas o matrices de transición, verificar los valores mínimos por capa puede colapsar el espacio de búsqueda de $27^{27}$ a unas pocas decenas de miles de caminos exactos.
- Combinar dos restricciones independientes (una local por bigramas y un hash polinomial global) permite eliminar falsos positivos sin necesidad de heurísticas ni diccionarios externos.
