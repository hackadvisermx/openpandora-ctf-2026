# 75 — lactf-1986

- **Categoría:** `rev`
- **Puntos:** `200`
- **ID CTFd:** `105`

## Objetivo

Extraer el ejecutable MS-DOS `CHALL.EXE` desde la imagen de disquete FAT12 `CHALL.IMG`, analizar su rutina de verificación de 16 bits y recuperar la bandera mediante fuerza bruta sobre el estado inicial de 20 bits de su LFSR.

## Análisis paso a paso

1. **Extracción desde la imagen FAT12 (`CHALL.IMG`):**
   `CHALL.IMG` es una imagen de disquete de 1.44 MB (1,474,560 bytes) con sistema de archivos FAT12 (`512` bytes/sector, `1` sector/clúster, `2` tablas FAT de `9` sectores). Al recorrer el directorio raíz encontramos un único archivo: `CHALL.EXE` (9,990 bytes).

2. **Análisis de cabecera MZ y segmentos (`CHALL.EXE`):**
   El binario tiene cabecera MZ de `0x30` bytes y código de arranque que fija `DS = 0x0239` (desplazamiento `0x2390` dentro de la imagen). En el segmento de datos aparecen las cadenas de validación y, en `DS:0x0146`, un arreglo cifrado de `0x49` (73) bytes.

3. **Lógica de verificación en `main()` (`0000:00b0`):**
   - Verifica que la entrada comience con `"lactf{"`.
   - Calcula una semilla de **20 bits** a partir de la entrada completa:
     `h = (h * 67 + c) & 0xFFFFF`.
   - Itera `0x49` veces avanzando un **LFSR de 20 bits** (`bit = ((s >> 3) ^ s) & 1; s = ((s >> 1) | (bit << 19)) & 0xFFFFF`), y compara `input[i] ^ (s & 0xFF)` contra `expected[i]`.

4. **Recuperación por espacio de estado reducido ($2^{20}$):**
   Como la semilla tiene solo 20 bits ($2^{20} = 1{,}048{,}576$ estados posibles) y conocemos los primeros 6 bytes (`"lactf{"`), probamos todos los estados iniciales filtrando por los primeros 6 bytes del *keystream* (`expected[0..5] ^ b"lactf{"`) y verificamos cuál produce una cadena cuyo *hash* polinomial coincide con el estado inicial candidato (`0xf3fb5`).

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` junto a `CHALL.IMG`:

```python
#!/usr/bin/env python3
import struct
from pathlib import Path


def extract_exe_from_fat12(img_bytes: bytes, target_name: str = "CHALL.EXE") -> bytes:
    bps, spc, res, nfats, nroot, _totsec, _media, spf = struct.unpack(
        "<HBHBHHBH", img_bytes[11:24]
    )
    fat_off = res * bps
    root_off = fat_off + nfats * spf * bps
    data_off = root_off + nroot * 32

    def fat12_next(c: int) -> int:
        off = fat_off + (c * 3) // 2
        val = struct.unpack("<H", img_bytes[off : off + 2])[0]
        return (val >> 4) if (c & 1) else (val & 0xFFF)

    for i in range(nroot):
        ent = img_bytes[root_off + i * 32 : root_off + (i + 1) * 32]
        if ent[0] == 0:
            break
        if ent[0] == 0xE5 or ent[11] == 0x0F:
            continue
        name = ent[0:8].decode("ascii", "replace").strip()
        ext = ent[8:11].decode("ascii", "replace").strip()
        if f"{name}.{ext}" == target_name:
            clus, size = struct.unpack("<HI", ent[26:32])
            out = bytearray()
            while clus < 0xFF8 and len(out) < size:
                off = data_off + (clus - 2) * spc * bps
                out.extend(img_bytes[off : off + spc * bps])
                clus = fat12_next(clus)
            return bytes(out[:size])

    raise FileNotFoundError(f"{target_name} not found in FAT12 image")


def hash_str(b: bytes) -> int:
    s = 0
    for c in b:
        s = (s * 67 + c) & 0xFFFFF
    return s


def lfsr_step(s: int) -> int:
    bit = ((s >> 3) ^ s) & 1
    return ((s >> 1) | (bit << 19)) & 0xFFFFF


def solve(img_path: Path) -> str:
    exe = extract_exe_from_fat12(img_path.read_bytes(), "CHALL.EXE")
    hdr_size = struct.unpack("<H", exe[8:10])[0] * 16
    img = exe[hdr_size:]

    # DS = 0x0239 (según reubicaciones MZ), texto cifrado en DS:0x0146, longitud 0x49 (73)
    ds_base = 0x0239 * 16
    expected = img[ds_base + 0x0146 : ds_base + 0x0146 + 0x49]

    prefix = b"lactf{"
    target_prefix_stream = [expected[i] ^ prefix[i] for i in range(len(prefix))]

    for init in range(1 << 20):
        s = init
        for want in target_prefix_stream:
            s = lfsr_step(s)
            if (s & 0xFF) != want:
                break
        else:
            s = init
            dec = bytearray()
            for b in expected:
                s = lfsr_step(s)
                dec.append(b ^ (s & 0xFF))
            if hash_str(dec) == init:
                return dec.decode("ascii")

    raise RuntimeError("Flag not found")


if __name__ == "__main__":
    flag = solve(Path(__file__).with_name("CHALL.IMG"))
    print(flag)
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`lactf{3asy_3nough_7o_8rute_f0rce_bu7_n0t_ea5y_en0ugh_jus7_t0_brut3_forc3}`

## Lecciones aprendidas

- Comprender la estructura básica de FAT12 y de las cabeceras MZ de MS-DOS permite extraer y analizar ejecutables antiguos directamente en Python sin depender de emuladores.
- Reducir el tamaño efectivo de la semilla de un LFSR (en este caso a 20 bits) permite ataques de fuerza bruta en fracciones de segundo cuando existe un prefijo conocido del texto plano.
