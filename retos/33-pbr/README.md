# 33 — pbr

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 62  

## Objetivo

Recuperar la flag embebida en el shader SPIR-V contenido dentro del binario Rust/Vulkano `pbr`.

## Análisis paso a paso

1. **Localización del módulo SPIR-V:**
   El binario `pbr` (ELF64 x86-64) incluye compilado un shader de fragmentos Vulkan (`sea_frag`) en formato binario SPIR-V. Buscando el número mágico little-endian de SPIR-V (`0x07230203`, bytes `03 02 23 07`) se localiza el módulo en el rango de offsets `0xa6338..0xb692c`.

2. **Extracción de constantes en SPIR-V:**
   El flujo de instrucciones SPIR-V está compuesto por palabras de 32 bits (`word_count << 16 | opcode`). Analizando las instrucciones `OpConstant` (opcode `43`) y `OpConstantComposite` (opcode `44`) dentro del módulo se identifican:
   - Un arreglo de 210 enteros con las sumas esperadas tras las rondas de verificación.
   - Tres matrices `mat4` de punto flotante (`OpConstantComposite` con IDs `200`, `189` y `178`), de 16 elementos cada una (48 bytes en total).

3. **Inversión de la transformación del shader:**
   El shader aplica 69 pasos sobre los tres bloques de 16 bytes (`~x & 0xff`, una permutación 4×4 y `+1`). Al invertir el proceso sobre los valores enteros extraídos de cada `mat4`:
   - Cada elemento se transforma mediante `251 - int(x)`.
   - Se aplica la permutación de índices `p = [4, 1, 2, 11, 5, 12, 0, 13, 6, 14, 7, 9, 15, 3, 10, 8]`.
   - Concatenando los tres bloques en el orden de los IDs `(200, 189, 178)` se reconstruyen los 48 caracteres de la flag.

## Procedimiento reproducible

1. Verificar la presencia del módulo SPIR-V en el binario:

```bash
file pbr
python3 -c 'data = open("pbr","rb").read(); print(hex(data.find(b"\x03\x02\x23\x07")))'
```

2. Ejecutar el siguiente script en Python para parsear el módulo SPIR-V, resolver las tres matrices `mat4` e invertir la permutación y el desplazamiento:

```python
#!/usr/bin/env python3
import struct

with open("pbr", "rb") as f:
    data = f.read()

spv = data[0xa6338:0xb692c]
words = struct.unpack(f"<{len(spv) // 4}I", spv)

consts = {}
composites = {}
i = 5
while i < len(words):
    wc = words[i] >> 16
    op = words[i] & 0xFFFF
    if wc == 0:
        break
    if op == 43:  # OpConstant
        consts[words[i + 2]] = words[i + 3]
    elif op == 44:  # OpConstantComposite
        composites[words[i + 2]] = words[i + 3:i + wc]
    i += wc

def resolve(cid):
    if cid in consts:
        return struct.unpack("<f", struct.pack("<I", consts[cid]))[0]
    return [resolve(m) for m in composites[cid]]

p = [4, 1, 2, 11, 5, 12, 0, 13, 6, 14, 7, 9, 15, 3, 10, 8]
flag = []
for cid in (200, 189, 178):
    flat = [int(x) for col in resolve(cid) for x in col]
    flag.extend(chr(251 - flat[p[k]]) for k in range(16))

print("".join(flag))
```

## Resultado

`lactf{ru5t_vu1k4n_n_sp1rv_mak3_pr3tty_ba53d_r3v}`

## Lecciones aprendidas

- Los shaders compilados en SPIR-V conservan una estructura binaria regular de palabras de 32 bits fácil de parsear directamente en Python sin necesidad de herramientas externas.
- Incluso cuando la lógica de validación reside en la GPU (mediante Vulkano/SPIR-V), las constantes de verificación (`OpConstant` y `OpConstantComposite`) permanecen accesibles de forma estática en el binario.
