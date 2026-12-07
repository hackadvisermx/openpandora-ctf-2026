# 65 — the-fish

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 59  

## Objetivo

Recuperar la flag validada por el programa esotérico `><>` (Fish) embebido junto con su intérprete modificado en `fish.py`.

## Análisis paso a paso

1. Al revisar `fish.py`, se observa un intérprete estándar de `><>` con una modificación específica en la instrucción `"n"` (líneas 296–301): en lugar de imprimir el número en la cima de la pila, compara el valor extraído `n` contra una constante entera de 903 dígitos decimales (3000 bits) e imprime `><>? ><>! (Indeed, that is the flag!)` en caso de coincidencia.
2. El programa `><>` almacenado en la variable `fisherator` (línea 398) recibe los códigos ASCII de la flag en la pila (`[int(ord(c)) for c in flag]`):
   ```text
   r0!&4:*:**+&5:*0l2=?.~~20."W"01&:&1=}@{?.{2*"E"0&:&2%0=?.&3*1+&}}1+{{.&2,:&}@{1=?.{56*0.n;
   ```
3. Su comportamiento se divide en dos fases:
   - **Empaquetado:** Invierte la pila (`r`) y acumula los bytes en base $256$ dentro de un único entero $N$ en orden big-endian (`4:*:**+` calcula $4^4 = 256$).
   - **Trayectoria de Collatz comprimida:** Inicializa un acumulador $c = 1$ en la pila y ejecuta el bucle mientras $N \neq 1$:
     - Multiplica $c \leftarrow 2c$ (`2*`).
     - Si $N$ es par (`&2%0=`), divide $N \leftarrow N / 2$ (`&2,:&`), dejando el bit menos significativo de $c$ en `0`.
     - Si $N$ es impar, calcula $N \leftarrow 3N + 1$ (`&3*1+&`), suma $1$ a $c$ (`}}1+{{`) y salta al bloque de división por $2$ (`&2,:&`), realizando en un solo paso comprimido la operación $N \leftarrow (3N + 1) / 2$ y registrando un bit `1` en $c$.
   - Cuando $N = 1$, coloca $c$ en la cima de la pila y ejecuta `n;` para compararlo contra la constante de 903 dígitos.
4. La codificación de la trayectoria en los bits de $c$ (descartando el bit `1` inicial) es completamente invertible desde el estado final $N = 1$ recorriendo los bits de derecha a izquierda:
   - Si el bit es `0`: el paso directo fue $N \leftarrow N / 2$, por lo que el inverso es $N \leftarrow 2N$.
   - Si el bit es `1`: el paso directo fue $N \leftarrow (3N + 1) / 2$, por lo que el inverso es $N \leftarrow (2N - 1) / 3$.
5. Al finalizar la reconstrucción se obtiene el entero original $N$, cuya representación en bytes big-endian es la flag.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
import re

with open("fish.py", "r", encoding="utf-8") as f:
    src = f.read()

c = int(re.search(r"if n == (\d+):", src).group(1))
bits = bin(c)[3:]  # omitir el prefijo '0b' y el bit inicial '1'

n = 1
for b in reversed(bits):
    if b == "0":
        n *= 2
    else:
        assert (2 * n - 1) % 3 == 0
        n = (2 * n - 1) // 3

flag = n.to_bytes((n.bit_length() + 7) // 8, "big").decode("ascii")
print(flag)
EOF
```

Verificación directa con `fish.py`:

```bash
echo "lactf{7h3r3_m4y_83_50m3_155u35_w17h_7h15_1f_7h3_c011472_c0nj3c7ur3_15_d15pr0v3n}" | python3 fish.py
```

## Resultado

`lactf{7h3r3_m4y_83_50m3_155u35_w17h_7h15_1f_7h3_c011472_c0nj3c7ur3_15_d15pr0v3n}`

## Lecciones aprendidas

- En lenguajes esotéricos 2D como `><>`, el control de flujo mediante saltos absolutos (`?.`) permite reutilizar bloques (en este caso, la división por 2 tras `3N + 1`), lo cual es clave detectar al derivar la función inversa.
- Aunque la conjetura de Collatz no permite predecir la longitud de una trayectoria hacia adelante, registrar la secuencia de paridades convierte la función en una biyección trivialmente invertible hacia atrás desde $N = 1$.
