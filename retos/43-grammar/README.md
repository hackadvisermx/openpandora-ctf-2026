# 43 — grammar

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 73  

## Objetivo

Reconstruir la cadena derivada por la gramática libre de contexto descrita en `grammar-notes.txt` a partir del árbol sintáctico coloreado `tree.png`.

## Análisis paso a paso

1. **Reglas de la gramática (`grammar-notes.txt`):**
   - `flag = start, word, {underscore, word}, end` con `start = "h", "v", "m", "{"`, `underscore = "_"` y `end = "}"`.
   - Cada `word` se compone de uno o más `fragment`: `cd | vc | vd | c | d`.
   - Las cadenas de no terminales determinan unívocamente cada carácter terminal según su profundidad:
     - **Consonantes (`con`):** `1` paso $\rightarrow$ `"f"`, `2` $\rightarrow$ `"g"`, `3` $\rightarrow$ `"p"`, `4` $\rightarrow$ `"t"`, `5` $\rightarrow$ `"r"`.
     - **Vocales (`vow`):** `1` paso $\rightarrow$ `"e"`, `2` $\rightarrow$ `"o"`, `3` $\rightarrow$ `"u"`.
     - **Dígitos (`dig`):** `1` paso $\rightarrow$ `"0"`, `2` $\rightarrow$ `"1"`, `3` $\rightarrow$ `"4"`, `4` $\rightarrow$ `"5"`.

2. **Lectura de las ramas de `tree.png`:**
   El árbol tiene 5 hijos principales bajo la raíz (`start`, primer `word`, `underscore`, segundo `word`, `end`) y los círculos coloreados siguen la secuencia `AB BBCCB` (`A` = naranja, `B` = rojo, `C` = morado):
   - **Primer `word` (`AB`):**
     - `A` (naranja) se ramifica en dos hijos (`cd = con, dig`): la rama izquierda tiene 2 círculos negros (`con -> con2 -> "g"`) y la derecha 1 círculo negro (`dig -> "0"`), produciendo `"g0"`.
     - `B` (rojo) tiene 1 hijo con 4 círculos negros (`con -> con2 -> con3 -> con4 -> "t"`), produciendo `"t"`.
     - Primer `word`: `"g0t"`.
   - **Separador:** `"_"`.
   - **Segundo `word` (`BBCCB`):**
     - `B` (rojo, 3 círculos negros): `con -> con2 -> con3 -> "p"`.
     - `B` (rojo, 5 círculos negros): `con -> con2 -> con3 -> con4 -> con5 -> "r"`.
     - `C` (morado, 1 círculo negro): `d -> dig -> "0"`.
     - `C` (morado, 1 círculo negro): `d -> dig -> "0"`.
     - `B` (rojo, 1 círculo negro): `con -> "f"`.
     - Segundo `word`: `"pr00f"`.

3. **Formato final:**
   Ensamblando la derivación y aplicando el prefijo estándar `HVM{...}` de la competición se obtiene `HVM{g0t_pr00f}`.

## Procedimiento reproducible

1. Revisar la gramática en `grammar-notes.txt` y abrir `tree.png` para contar los círculos en cada rama:

```bash
cat grammar-notes.txt
```

2. Ejecutar el siguiente script en Python para verificar la correspondencia entre profundidades de nodos y terminales de la gramática:

```python
#!/usr/bin/env python3
con_by_depth = {1: "f", 2: "g", 3: "p", 4: "t", 5: "r"}
dig_by_depth = {1: "0", 2: "1", 3: "4", 4: "5"}

# Primer word: A (cd: 2, 1) + B (c: 4)
word1 = con_by_depth[2] + dig_by_depth[1] + con_by_depth[4]

# Segundo word: B (3) + B (5) + C (1) + C (1) + B (1)
word2 = (
    con_by_depth[3]
    + con_by_depth[5]
    + dig_by_depth[1]
    + dig_by_depth[1]
    + con_by_depth[1]
)

print(f"HVM{{{word1}_{word2}}}")
```

## Resultado

`HVM{g0t_pr00f}`

## Lecciones aprendidas

- En gramáticas libres de contexto con producciones encadenadas (`con -> con2 -> ... -> con5`), la profundidad de cada subárbol de derivación identifica de forma única el símbolo terminal generado, incluso cuando las etiquetas de los nodos internos han sido omitidas.
