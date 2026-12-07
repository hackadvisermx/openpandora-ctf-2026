# 89 — Symatrix

- **Categoría:** `misc`
- **Puntos:** `300`
- **ID CTFd:** `137`

## Objetivo

Analizar el codificador esteganográfico `encoder.py` / `encoder.c` para comprender cómo se ocultan los bits de la bandera dentro de la imagen reflejada `symatrix.png` (`1546x1020`) y construir un decodificador que recupere el mensaje original.

## Análisis paso a paso

1. **Inspección de `encoder.py`:**
   - Convierte `flag.txt` a hexadecimal y luego a una cadena binaria.
   - Crea una imagen RGB de doble ancho (`1546 = 773 * 2`).
   - Recorre cada fila `y` y columna `x` de la imagen original: copia `(R, G, B)` en la mitad izquierda `(x, y)` y escribe su reflejo horizontal en `(width - 1 - x, y)`.
   - Cuando incrusta un bit `b` (`0` o `1`), suma `(0, 1, b)` al píxel reflejado de la mitad derecha, produciendo `(R, G + 1, B + b)`.

2. **Decodificación sin necesidad de `original.png`:**
   Como la mitad izquierda de `symatrix.png` conserva los píxeles sin modificar y la mitad derecha contiene el reflejo con los bits incrustados, basta comparar `(x, y)` contra `(width - 1 - x, y)` en orden por filas:
   - Si los píxeles difieren, verificamos `R_right == R_left` y `G_right == G_left + 1`, y extraemos `b = B_right - B_left`.
   - Agrupando los 232 bits recuperados en 29 bytes (`232 / 8 = 29`) obtenemos la bandera en UTF-8.

## Procedimiento reproducible

1. Guardar el siguiente script (solo librería estándar de Python) como `solve.py` junto a `symatrix.png`:

```python
#!/usr/bin/env python3
import os
import struct
import zlib


def read_png_rgb(path: str):
    with open(path, "rb") as f:
        data = f.read()

    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a valid PNG file")

    pos = 8
    idat = bytearray()
    width = height = None

    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, comp, filt, inter = struct.unpack(
                ">IIBBBBB", chunk
            )
            if (bit_depth, color_type, comp, filt, inter) != (8, 2, 0, 0, 0):
                raise ValueError(
                    f"Unsupported PNG format: depth={bit_depth}, type={color_type}"
                )
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break

    raw = zlib.decompress(bytes(idat))
    bpp = 3
    stride = width * bpp
    rows = []
    prev = bytearray(stride)
    idx = 0

    for _ in range(height):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx : idx + stride])
        idx += stride

        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                row[i] = (row[i] + ((a + b) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        else:
            raise ValueError(f"Unknown PNG filter type: {ftype}")

        rows.append(row)
        prev = row

    return width, height, rows


def decode_symatrix(png_path: str) -> str:
    width, height, rows = read_png_rgb(png_path)
    half_width = width // 2
    bits = []

    for y in range(height):
        row = rows[y]
        for x in range(half_width):
            lx = x * 3
            rx = (width - 1 - x) * 3
            lr, lg, lb = row[lx], row[lx + 1], row[lx + 2]
            rr, rg, rb = row[rx], row[rx + 1], row[rx + 2]

            if (lr, lg, lb) != (rr, rg, rb):
                if rr != lr or rg != lg + 1 or rb not in (lb, lb + 1):
                    raise ValueError(
                        f"Unexpected pixel diff at ({x}, {y}): "
                        f"left={(lr, lg, lb)} right={(rr, rg, rb)}"
                    )
                bits.append(str(rb - lb))

    bstr = "".join(bits)
    if len(bstr) % 8 != 0:
        bstr = bstr.zfill(((len(bstr) + 7) // 8) * 8)

    raw_bytes = bytes(int(bstr[i : i + 8], 2) for i in range(0, len(bstr), 8))
    return raw_bytes.decode("utf-8")


if __name__ == "__main__":
    img_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "symatrix.png")
    print(decode_symatrix(img_path))
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_symatrix_777c54667735}`

## Lecciones aprendidas

- Cuando un esquema esteganográfico almacena una copia de referencia junto a la versión modificada (en este caso mediante simetría horizontal), el mensaje se vuelve trivialmente recuperable por comparación diferencial directa, sin importar que el espaciado entre píxeles sea pseudoaleatorio.
