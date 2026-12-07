# 51 — not-just-a-hobby

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 108  

## Objetivo

Interpretar el módulo Verilog `v.v` y renderizar los píxeles válidos para leer la flag dibujada.

## Análisis paso a paso

1. **Interfaz del módulo `v`:** El archivo `v.v` (5,264 líneas) declara dos entradas de 7 bits: `input [6:0] x` e `input [6:0] y`, por lo que sus valores válidos están comprendidos en el rango `[0, 127]`.
2. **Semántica de literales en Verilog:** Dentro del bloque `always @(*)`, aparecen 15,745 condiciones de la forma `(x == <val_x> && y == <val_y>)` que activan la salida VGA. Sin embargo, los literales están mezclados entre dos formatos:
   - **Literales con ancho explícito (`7'dN`):** En Verilog, un literal `7'dN` se trunca automáticamente a 7 bits antes de compararse, es decir, equivale a `N & 0x7F` (`N % 128`). Por ejemplo, `7'd582` evalúa a `582 % 128 = 70`.
   - **Literales enteros sin tamaño (`N`):** Tienen un ancho por defecto de 32 bits. Si `N >= 128`, al extender `x` o `y` (de 7 bits) con ceros a la izquierda para la comparación, la igualdad `(x == N)` es **siempre falsa** y actúa como ruido/señuelo.
3. **Filtrado y renderizado:** Conservando únicamente las tuplas donde ambos operandos pueden coincidir con una señal de 7 bits (truncando los `7'dN` módulo 128 y descartando los literales sin tamaño $\ge 128$), se obtienen 4,801 pares únicos `(x, y)` en una cuadrícula de $128 \times 128$, que al dibujarse muestran la flag.

## Procedimiento reproducible

El siguiente script extrae los píxeles válidos aplicando la semántica de 7 bits y genera una imagen `out.png` (y además imprime una vista previa en ASCII si no se dispone de `Pillow`):

```python
import re

with open("v.v", "r", encoding="utf-8") as f:
    src = f.read()

def eval_7bit(token):
    if token.startswith("7'd"):
        return int(token[3:]) & 0x7F
    val = int(token)
    return val if 0 <= val < 128 else None

points = set()
for m in re.finditer(r"\(x == ([^\s&]+) && y == ([^\s)]+)\)", src):
    xv = eval_7bit(m.group(1))
    yv = eval_7bit(m.group(2))
    if xv is not None and yv is not None:
        points.add((xv, yv))

print(f"Píxeles válidos: {len(points)}")

try:
    from PIL import Image
    img = Image.new("RGB", (128, 128), "black")
    for x, y in points:
        img.putpixel((x, y), (255, 255, 255))
    img.save("out.png")
    print("Imagen guardada en out.png")
except ImportError:
    for y in range(128):
        row = "".join("#" if (x, y) in points else " " for x in range(128))
        if "#" in row:
            print(row)
```

## Resultado

`HVM{n0t_just4_h0bby}`

## Lecciones aprendidas

- En lenguajes de descripción de hardware (Verilog), el ancho de bits de los literales altera directamente el resultado de las comparaciones: `7'dN` trunca a 7 bits, mientras que un entero sin tamaño se compara en 32 bits.
- Modelar con precisión las reglas de tamaño de operandos permite filtrar automáticamente miles de condiciones inalcanzables en circuitos combinacionales ofuscados.
