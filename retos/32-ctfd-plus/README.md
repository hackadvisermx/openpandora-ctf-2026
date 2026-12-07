# 32 — ctfd-plus

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 61  

## Objetivo

Recuperar la flag validada por el binario ELF `ctfd_plus` mediante ingeniería inversa estática de su función de transformación.

## Análisis paso a paso

1. **Identificación del binario y desensamblado de `main`:**
   `ctfd_plus` es un ejecutable ELF de 64 bits (x86-64, PIE, *stripped*). Al desensamblar la sección `.text` con `objdump -d`, la rutina principal (`0x1070`) lee hasta 256 bytes con `fgets`, elimina el salto de línea con `strcspn` y recorre 47 índices (`%rsi = 0..46`, `cmpq $0x2f, %rsi`).

2. **Bucle de verificación:**
   En cada iteración `i`:
   - Carga un entero sin signo de 32 bits desde la tabla en `.data` en `0x4060` (offset de archivo `0x3060`): `movl (%r8,%rsi,4), %edi`.
   - Llama a la función en `0x1230` pasándole dicho entero en `%edi`.
   - Compara el byte menos significativo retornado (`%al`) con el carácter `entrada[i]`: `cmpb (%rbx,%rsi), %al`.

3. **Función de transformación (`0x1230`):**
   La función inicializa un acumulador `eax = 0` y ejecuta exactamente 32 rondas (`ecx = 0..31`) sobre `edi` en aritmética de 32 bits sin signo:
   - `edi = (edi * edi) & 0xffffffff`
   - `edi = ror32(edi, ecx)`
   - `edi = (edi * 0x1337) & 0xffffffff`
   - `edi = (edi + 0x4201337) & 0xffffffff`
   - `edi ^= eax`
   - `eax = (eax + 0x13371337) & 0xffffffff`

   Al finalizar las 32 rondas, suma los cuatro bytes del entero `edi` módulo 256:
   `((edi >> 8) + (edi >> 16) + edi + (edi >> 24)) & 0xff`.

4. **Observación sobre el índice 46:**
   Los primeros 46 enteros producen los caracteres de la flag (`46` bytes); el elemento 47 (`vals[46]`) produce un espacio (`0x20`), que corresponde al carácter final esperado por el bucle de longitud `0x2f`.

## Procedimiento reproducible

1. Inspeccionar el binario y localizar la tabla y la función de verificación:

```bash
file ctfd_plus
objdump -d ctfd_plus | sed -n '/0000000000001070/,/0000000000001270/p'
```

2. Ejecutar el siguiente script en Python para extraer los 47 enteros de `.data` (offset `0x3060`) y reimplementar la función `0x1230`:

```python
#!/usr/bin/env python3
import struct

def ror32(x: int, n: int) -> int:
    n &= 31
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF

def transform(edi: int) -> int:
    eax = 0
    for ecx in range(32):
        edi = (edi * edi) & 0xFFFFFFFF
        edi = ror32(edi, ecx)
        edi = (edi * 0x1337) & 0xFFFFFFFF
        edi = (edi + 0x4201337) & 0xFFFFFFFF
        edi ^= eax
        eax = (eax + 0x13371337) & 0xFFFFFFFF
    return ((edi >> 8) + (edi >> 16) + edi + (edi >> 24)) & 0xFF

with open("ctfd_plus", "rb") as f:
    data = f.read()

vals = struct.unpack_from("<47I", data, 0x3060)
raw = "".join(chr(transform(v)) for v in vals)
print(raw.strip())
```

## Resultado

`lactf{m4yb3_th3r3_1s_s0m3_m3r1t_t0_us1ng_4_db}`

## Lecciones aprendidas

- Cuando un binario compara la entrada carácter a carácter contra el resultado determinista de una función pura sobre constantes estáticas, no es necesario invertir la función: basta con reimplementarla y evaluarla sobre la tabla de datos.
- En aritmética de 32 bits en x86 (`imull`, `addl`, `rorl`), es imprescindible aplicar la máscara `& 0xFFFFFFFF` en Python para emular correctamente el desbordamiento sin signo.
