# 41 — technically-correct

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 71  

## Objetivo

Analizar el binario ELF malformado `technically_correct` y recuperar la cadena de entrada aceptada en `argv[1]`.

## Análisis paso a paso

1. **Cabecera ELF intencionadamente malformada:**
   Los primeros 16 bytes (`e_ident`) declaran `EI_CLASS = 1` (ELF32) y `EI_DATA = 2` (big-endian) para confundir a herramientas de análisis estándar como `objdump` o `readelf`. Sin embargo, el kernel de Linux ignora esos campos de `e_ident` y parsea el resto de la cabecera como **ELF64 little-endian** válido:
   - `e_entry = 0x5c7d084c137`
   - `e_phoff = 0x3a` (solapándose parcialmente con la cabecera ELF)
   - `e_phentsize = 56`, `e_phnum = 61` segmentos `PT_LOAD` de 4096 bytes (`0x1000`) cada uno.

2. **Stub de descifrado en `e_entry`:**
   En `0x5c7d084c137` (offset de archivo `0x1d137`), el código aplica XOR con la clave de 64 bits `0x8ffc28c0c4a451f7` sobre `0x14` QWORDs (160 bytes) a partir de `0x5c7d084c570` (`0x1d570` en disco) y salta al bloque descifrado.

3. **Autómata con punteros ofuscados:**
   Tras una comprobación inicial mediante `syscall ptrace`, el código descifrado recorre `argv[1]` carácter a carácter (`0x20 <= c <= 0x7e`), iniciando el estado en `rbx = 0xf84bc1f88e8` y exigiendo finalizar exactamente en `0x7038fc00be0`. En cada transición:
   - Calcula la dirección de tabla `rdx = rbx + (c - 0x20) * 8`.
   - Lee el QWORD `val = [rdx]`.
   - Calcula el siguiente estado mediante:
     $$v = (((\text{val} \oplus \text{rdx}) \cdot \text{0xb216cb3c48c1e693}) + \text{0xc200c6d3267c529d}) \bmod 2^{64}$$

4. **Resolución por BFS:**
   Mapeando las 61 páginas `PT_LOAD` en Python y ejecutando una búsqueda en anchura (BFS) desde `0xf84bc1f88e8` hasta `0x7038fc00be0` restringida a punteros válidos dentro de los segmentos mapeados, se obtiene la cadena única.

## Procedimiento reproducible

1. Ejecutar el siguiente script en Python para parsear la cabecera ELF64 a partir de `0x18`, cargar los 61 segmentos `PT_LOAD` y ejecutar el BFS sobre el autómata ofuscado:

```python
#!/usr/bin/env python3
import struct
from collections import deque

with open("technically_correct", "rb") as f:
    data = f.read()

e_entry, e_phoff, e_shoff, e_flags, e_ehsize, e_phentsize, e_phnum = struct.unpack_from(
    "<QQQIHHH", data, 0x18
)

mem = {}
for i in range(e_phnum):
    off = e_phoff + i * e_phentsize
    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
        "<IIQQQQQQ", data, off
    )
    if p_type == 1:  # PT_LOAD
        mem[p_vaddr & ~0xFFF] = data[p_offset:p_offset + p_filesz]

def read_qword(addr: int):
    page = addr & ~0xFFF
    off = addr & 0xFFF
    if page in mem and off + 8 <= len(mem[page]):
        return struct.unpack_from("<Q", mem[page], off)[0]
    return None

MUL = 0xB216CB3C48C1E693
ADD = 0xC200C6D3267C529D
MASK = 0xFFFFFFFFFFFFFFFF

start = 0xF84BC1F88E8
target = 0x7038FC00BE0

q = deque([(start, "")])
visited = {start}
while q:
    u, path = q.popleft()
    if u == target:
        print(path)
        break
    for c in range(0x20, 0x7F):
        rdx = u + (c - 0x20) * 8
        val = read_qword(rdx)
        if val is None:
            continue
        v = (((val ^ rdx) * MUL) + ADD) & MASK
        if v not in visited and (v == target or (v & ~0xFFF) in mem):
            visited.add(v)
            q.append((v, path + chr(c)))
```

## Resultado

`lactf{i_l0v3_l1nux_elf_p4rs1ng}`

## Lecciones aprendidas

- El cargador ELF del kernel de Linux valida menos campos de `e_ident` de lo que exigen herramientas de usuario como `readelf` o `objdump`; escribir un parser mínimo en Python a partir de los offsets reales de `Elf64_Ehdr` y `Elf64_Phdr` evita estas trampas.
- En autómatas sobre punteros virtuales, combinar `val ^ rdx` con una transformación afín (`* MUL + ADD mod 2^64`) impide leer las direcciones destino directamente en disco, pero resulta trivial de evaluar al mapear los segmentos `PT_LOAD`.
