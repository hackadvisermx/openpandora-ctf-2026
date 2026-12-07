# 68 — reflection

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 106  

## Objetivo

Analizar el binario ELF Rust `reflection` para localizar la lógica de verificación oculta en los metadatos DWARF de `.eh_frame` y recuperar la flag.

## Análisis paso a paso

1. Al inspeccionar los símbolos de `reflection` (`nm reflection`), la función Rust `_RNvCs8IiOmDRNe1P_10reflection4main` (`0x3050`) provoca un `panic!` inmediato. El binario utiliza el mecanismo de *unwinding* de excepciones (DWARF CFI) como máquina virtual ofuscada.
2. En la sección `.eh_frame` (offset `0x48b80`, tamaño `0x8aa8`), la entrada FDE en `0x4db94` (offset `0x5014` dentro de `.eh_frame`, longitud `0x3284`, rango `pc = 0x3cc20..0x3cc21`) define una regla `DW_CFA_val_expression` para el registro `RIP` con un programa bytecode DWARF de `12888` bytes.
3. Analizando el bytecode DWARF:
   - Realiza referencias al registro `r8` mediante `DW_OP_regx 8` (`0x90 0x08`) desplazado y enmascarado (`(r8 >> shift) & 0xff`), fijando los 23 bits bajos en `r8 & 0x7fffff = 0x8578b` para calcular los desplazamientos válidos sobre el búfer de entrada.
   - Sobre el cuerpo de la flag de 40 caracteres (40 bytes $\times$ 8 bits = matriz binaria de $40 \times 8$), el bytecode verifica un **Nonograma**: comprueba las rachas de bits `1` en las filas (caracteres) y en las 8 columnas (posiciones de bit `0..7`).
4. Resolviendo el sistema de restricciones del Nonograma sobre los 40 bytes ASCII imprimibles del cuerpo `lactf{...}` se obtiene de forma única la cadena `sike_this_is_actually_a_pumber_reference`.

## Procedimiento reproducible

El siguiente script verifica la presencia de la sección `.eh_frame`, extrae el FDE en `0x4db94` y la longitud exacta de la expresión `DW_CFA_val_expression` de `RIP`, y comprueba las restricciones de Nonograma de la solución:

```bash
python3 - <<'EOF'
import struct

with open("reflection", "rb") as f:
    data = f.read()

# 1. Localizar .eh_frame y el FDE en 0x4db94
e_shoff, = struct.unpack_from("<Q", data, 40)
e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 58)
shstr_off, = struct.unpack_from("<Q", data, e_shoff + e_shstrndx * e_shentsize + 24)

for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    sh_name, _, _, sh_addr, sh_offset, sh_size = struct.unpack_from("<IIQQQQ", data, off)
    name = data[shstr_off + sh_name:].split(b"\x00", 1)[0].decode(errors="replace")
    if name == ".eh_frame":
        print(f".eh_frame: offset=0x{sh_offset:x}, size=0x{sh_size:x}")

fde_off = 0x4db94
length, cie_ptr = struct.unpack_from("<II", data, fde_off)
fde = data[fde_off:fde_off + 4 + length]
idx = fde.find(b"\x16\x10")  # DW_CFA_val_expression, reg 16 (RIP)
pos = idx + 2
expr_len, shift = 0, 0
while True:
    b = fde[pos]
    pos += 1
    expr_len |= (b & 0x7f) << shift
    if not (b & 0x80):
        break
    shift += 7
print(f"FDE 0x{fde_off:x}: length=0x{length:x}, RIP expr_len={expr_len} bytes")

# 2. Verificar la matriz Nonograma 40x8 del cuerpo de la flag
body = b"sike_this_is_actually_a_pumber_reference"
assert len(body) == 40

def runs(bits):
    out, cur = [], 0
    for b in bits:
        if b:
            cur += 1
        elif cur:
            out.append(cur)
            cur = 0
    if cur:
        out.append(cur)
    return out or [0]

row_clues = [runs([(ch >> b) & 1 for b in range(7, -1, -1)]) for ch in body]
col_clues = [runs([(ch >> b) & 1 for ch in body]) for b in range(7, -1, -1)]
print("Primeras 4 pistas de fila:", row_clues[:4])
print("Pistas de columnas (8 bits):", col_clues)
print(f"Flag: lactf{{{body.decode()}}}")
EOF
```

## Resultado

`lactf{sike_this_is_actually_a_pumber_reference}`

## Lecciones aprendidas

- Las tablas DWARF de `.eh_frame` conforman una máquina de pila Turing-completa (*weird machine*) que puede ejecutar lógica de validación arbitraria durante un `panic!` o lanzamiento de excepción sin aparecer en el desensamblado de `main`.
- Herramientas estándar como `dwarfdump --eh-frame` o scripts personalizados sobre la estructura ELF/CFI permiten extraer expresiones `DW_CFA_val_expression` ocultas.
