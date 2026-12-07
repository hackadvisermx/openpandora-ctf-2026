# 34 — switcheroo

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 63  

## Objetivo

Recuperar la flag de 63 caracteres verificada por el binario ELF estático `switcheroo`.

## Análisis paso a paso

1. **Lectura y longitud de entrada:**
   Al desensamblar `.text` (`0x401000`), el binario escribe un mensaje por `stdout`, lee hasta `0x64` bytes con `syscall read` y exige que el número de bytes leídos sea exactamente `0x40` (`64` bytes: 63 caracteres de flag más el salto de línea `\n`).

2. **Estructura de la tabla de validación:**
   La sección `.data` se mapea en `0x402000` (offset de archivo `0x2000`). En `0x40203c` (offset de archivo `0x203c`) comienza una tabla de 128 entradas de 64 bits (`uint64_t`), indexada por el código ASCII de cada carácter `r9 = input[pos]` (`movq 0x40203c(,%r9,8), %r8`).

3. **Decodificación de cada entrada de 64 bits:**
   Para cada posición `pos` (`0..63`), el bucle:
   - Aplica `rolq $8, %r8`, colocando el byte más significativo en `%r8b`. Ese primer byte indica la cantidad `cnt` de posiciones válidas para ese carácter.
   - Repite `cnt` veces `rolq $8, %r8` y comprueba si algún byte coincide con `pos` (`cmpb %r10b, %r8b`). Si ninguna posición coincide, incrementa el contador de fallos `%r12`.
   - Exige `%r12 == 0` al final.

   Por tanto, cada entrada `ch` de la tabla contiene directamente la lista de índices `0..63` en los que aparece el carácter `chr(ch)`.

## Procedimiento reproducible

1. Inspeccionar las secciones y el desensamblado de `switcheroo`:

```bash
objdump -h switcheroo
objdump -d switcheroo
```

2. Ejecutar el siguiente script en Python para invertir la tabla de `.data` en el offset `0x203c`:

```python
#!/usr/bin/env python3
import struct

with open("switcheroo", "rb") as f:
    data = f.read()

table_off = 0x203C
flag = ["?"] * 64

for ch in range(128):
    r8 = struct.unpack_from("<Q", data, table_off + ch * 8)[0]
    cnt = (r8 >> 56) & 0xFF
    for j in range(cnt):
        pos = (r8 >> (56 - 8 * (j + 1))) & 0xFF
        if pos < 64:
            flag[pos] = chr(ch)

print("".join(flag).strip())
```

## Resultado

`HVM{sw1tch3d_4t_th3_l4st_s3c0nd_butn0b0dyw4s3v3rl00k1ngqu13tly}`

## Lecciones aprendidas

- En lugar de almacenar la cadena esperada de forma contigua, un verificador puede indexar por carácter ASCII y guardar las posiciones permitidas empaquetadas en enteros de 64 bits.
- Al ser una representación invertida (carácter $\rightarrow$ conjunto de índices), basta con recorrer la tabla completa de 128 entradas para reconstruir la cadena única en tiempo lineal.
