# 73 — breakroom-posters

**Categoría:** forensics  
**Puntos:** 200  
**ID CTFd:** 99  

## Objetivo

Extraer el mensaje oculto mediante esteganografía LSB en la imagen PNG `c06_breakroom_posters_event_open_01.png`.

## Análisis paso a paso

1. Al inspeccionar la cabecera `IHDR` de `c06_breakroom_posters_event_open_01.png`, la imagen tiene dimensiones `64x64` píxeles y tipo de color `2` (RGB, 3 bytes por píxel, 8 bits por canal).
2. Tras descomprimir los bloques `IDAT` con `zlib` y revertir los filtros de cada fila PNG (`None`, `Sub`, `Up`, `Average`, `Paeth`), se analiza el bit menos significativo (LSB) de los canales R, G y B.
3. Los datos ocultos se encuentran en el LSB del canal azul (`B`, índice de canal `2`) únicamente en las coordenadas pares `(y, x)` dentro de la región `y in range(8, 30, 2)` y `x in range(8, 56, 2)`, generando $11 \times 24 = 264$ bits en orden MSB-first.
4. Los primeros 16 bits codifican la longitud del payload en bits (`232` bits = `29` bytes).
5. Los siguientes `232` bits agrupados de 8 en 8 en orden MSB-first forman exactamente los 29 caracteres ASCII de la flag.

## Procedimiento reproducible

El siguiente script en Python puro (sin dependencias externas, usando únicamente `zlib` y `struct` de la biblioteca estándar) decodifica el PNG y extrae la flag:

```bash
python3 - <<'EOF'
import struct
import zlib

with open("c06_breakroom_posters_event_open_01.png", "rb") as f:
    data = f.read()

pos = 8
idat = bytearray()
while pos < len(data):
    ln, ctype = struct.unpack_from(">I4s", data, pos)
    if ctype == b"IHDR":
        w, h, _, ct = struct.unpack_from(">IIBB", data, pos + 8)
    elif ctype == b"IDAT":
        idat.extend(data[pos + 8 : pos + 8 + ln])
    pos += 12 + ln

raw = zlib.decompress(bytes(idat))
bpp = 4 if ct == 6 else 3
stride = w * bpp + 1
pixels = []
prev = bytearray(w * bpp)

for y in range(h):
    filt = raw[y * stride]
    row = bytearray(raw[y * stride + 1 : (y + 1) * stride])
    if filt == 1:
        for i in range(bpp, len(row)):
            row[i] = (row[i] + row[i - bpp]) & 0xFF
    elif filt == 2:
        for i in range(len(row)):
            row[i] = (row[i] + prev[i]) & 0xFF
    elif filt == 3:
        for i in range(len(row)):
            a = row[i - bpp] if i >= bpp else 0
            row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
    elif filt == 4:
        for i in range(len(row)):
            a = row[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            row[i] = (row[i] + pr) & 0xFF
    pixels.append(row)
    prev = row

bits = [pixels[y][x * bpp + 2] & 1 for y in range(8, 30, 2) for x in range(8, 56, 2)]
bit_len = int("".join(map(str, bits[:16])), 2)
msg_bits = bits[16 : 16 + bit_len]
flag = bytes(int("".join(map(str, msg_bits[i : i + 8])), 2) for i in range(0, len(msg_bits), 8))
print(flag.decode("ascii"))
EOF
```

## Resultado

`HVM{f225643ec46c48da036d1174}`

## Lecciones aprendidas

- En esteganografía sobre imágenes PNG, el payload puede estar restringido a una región rectangular específica, un único canal de color y un paso de muestreo (coordenadas pares) para reducir la distorsión visual y evitar detecciones ingenuas sobre el plano completo.
- Incluir una cabecera de longitud de 16 bits al inicio del flujo LSB permite delimitar con exactitud el mensaje sin depender de terminadores nulos.
