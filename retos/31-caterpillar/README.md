# 31 — caterpillar

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 60  

## Objetivo

Analizar el archivo JavaScript ofuscado `caterpillar.js` y extraer la flag que valida el condicional.

## Análisis paso a paso

1. **Estructura de `caterpillar.js`:**
   El archivo contiene una única sentencia `if (...)` con 29 condiciones conjuntivas (`&&`), cada una de la forma:
   ```js
   flag.charCodeAt(EXPR_INDICE) == EXPR_VALOR
   ```
   donde tanto `EXPR_INDICE` como `EXPR_VALOR` están escritas exclusivamente con repeticiones de `-~` seguidas de `[]`.

2. **Evaluación de `-~...[]` en JavaScript:**
   En JavaScript, los operadores unarios se evalúan de derecha a izquierda:
   - `~[]`: el arreglo vacío `[]` se convierte a número (`0`), y el NOT bit a bit `~0` produce `-1`.
   - `-~[]`: la negación aritmética de `-1` produce `1`.
   - En general, `-~x` equivale a `x + 1` para enteros de 32 bits.
   Por lo tanto, una expresión formada por $k$ repeticiones de `-~` aplicadas sobre `[]` evalúa exactamente al entero $k$ (con `[]` sin prefijo evaluando a `0`).

3. **Extracción directa:**
   Al contar el número de ocurrencias de `-~` en el argumento de `charCodeAt(...)` (índice $i \in [0, 28]$) y en el lado derecho de `==` (código ASCII), se reconstruye la flag completa de 29 caracteres sin necesidad de ejecutar el JavaScript ni hacer fuerza bruta.

## Procedimiento reproducible

Script autocontenido en Python (`solve.py`) usando expresiones regulares (nota: se usa `*` y no `+` en `(?:-~)*\[\]` para capturar también el índice `0`, escrito como `[]`):

```python
import re

with open("caterpillar.js", "r", encoding="utf-8") as f:
    js = f.read()

matches = re.findall(
    r"flag\.charCodeAt\(((?:-~)*\[\])\)\s*==\s*((?:-~)*\[\])",
    js,
)

chars = {idx.count("-~"): chr(val.count("-~")) for idx, val in matches}
flag = "".join(chars[i] for i in sorted(chars))

print("Caracteres extraídos:", len(chars))
print("Flag:", flag)
```

Ejecución:

```bash
python3 solve.py
```

## Resultado

`HVM{v3ry_hungry_st1ll_hungry}`

## Lecciones aprendidas

- La ofuscación basada en coerción de tipos de JavaScript (`JSFuck` / `-~[]`) representa constantes enteras de forma unaria; identificar el operador equivalente (`-~x === x + 1`) permite decodificar el programa estáticamente.
- Al escribir expresiones regulares para patrones unarios, es importante contemplar el caso base de 0 repeticiones (`*` en lugar de `+`) para no omitir el índice `0`.
