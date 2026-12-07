# 55 — north-gallery-door

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 13  

## Objetivo

Invertir la rutina de validación del binario ELF `door` (contenido en `door-v1225.zip`) para recuperar la clave de 29 bytes.

## Análisis paso a paso

1. **Descompresión y reconocimiento:** `door-v1225.zip` contiene el binario ELF de 64 bits `door`.
2. **Lógica de validación en `main` (`0x1209`):** Al desensamblar la función `main`, el programa solicita una cadena de entrada y verifica que su longitud sea exactamente `0x1d` (29 caracteres).
3. **Transformación XOR por índice:** Para cada posición $i \in [0, 28]$, el binario calcula:
   $$\text{val}_i = ((0\text{xc5} \cdot i + 0\text{x10}) \bmod 256) \oplus \text{input}[i]$$
   y compara cada byte resultante con los 29 bytes almacenados en la sección `.data` a partir de la dirección virtual `0x4020` (desplazamiento físico `0x3020` en el archivo ELF, dado que `.data` comienza en `sh_addr = 0x4000` y `sh_offset = 0x3000`).
4. **Inversión:** Como la operación XOR es involutiva ($A \oplus B = C \implies A = C \oplus B$), basta leer los 29 bytes en `0x4020` y aplicar XOR con `(0xc5 * i + 0x10) & 0xff`.

## Procedimiento reproducible

```bash
unzip -o door-v1225.zip
```

Script en Python que localiza automáticamente la sección `.data` en el ELF `door`, lee los 29 bytes en la dirección virtual `0x4020` e invierte el XOR:

```python
import struct

with open("door", "rb") as f:
    raw = f.read()

e_shoff = struct.unpack_from("<Q", raw, 40)[0]
e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", raw, 58)
shstr_off = struct.unpack_from("<Q", raw, e_shoff + e_shstrndx * e_shentsize + 24)[0]

data_vaddr = data_offset = None
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    sh_name, _, _, sh_addr, sh_offset, _ = struct.unpack_from("<IIQQQQ", raw, off)
    name = raw[shstr_off + sh_name :].split(b"\x00", 1)[0].decode(errors="ignore")
    if name == ".data":
        data_vaddr, data_offset = sh_addr, sh_offset
        break

target_offset = data_offset + (0x4020 - data_vaddr)
expected = raw[target_offset : target_offset + 29]

flag = bytes(((0xC5 * i + 0x10) & 0xFF) ^ b for i, b in enumerate(expected)).decode("ascii")
print("Flag:", flag)
```

## Resultado

`HVM{97c9f87d15affa749713a8fe}`

## Lecciones aprendidas

- Las comprobaciones carácter a carácter basadas en XOR dependiente del índice son trivialmente invertibles sin necesidad de fuerza bruta ni ejecución simbólica.
- Conocer la correspondencia entre direcciones virtuales (`sh_addr`) y desplazamientos en disco (`sh_offset`) en cabeceras ELF permite extraer constantes estáticas directamente mediante scripting.
