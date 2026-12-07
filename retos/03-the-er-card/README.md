# 03 — The ER Card

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 4  
**Archivo(s):** `er-card.zip` (`frame_060v3.png`)

## Objetivo

Extraer el mensaje oculto mediante esteganografía LSB (Least Significant Bit) en la imagen PNG `frame_060v3.png`.

## Análisis paso a paso

1. **Inspección de la estructura PNG:** al leer la cabecera `IHDR` de `frame_060v3.png`, se confirma una imagen de `640x360` píxeles, profundidad de 8 bits y tipo de color `2` (RGB sin canal alfa, 3 bytes por píxel).
2. **Descompresión de los datos de imagen (`IDAT`):** concatenando todos los chunks `IDAT` y descomprimiéndolos con `zlib`, cada fila ocupa `1 + 640 * 3 = 1921` bytes: 1 byte inicial de tipo de filtro PNG seguido de los 1920 bytes RGB de la fila.
3. **Verificación del filtro de la fila 0:** el byte de filtro de la primera fila (`raw[0]`) es `0` (`None`), por lo que los valores de píxel en la fila 0 no requieren reconstrucción diferencial (aunque el script contempla el filtro `1`/`Sub` de forma preventiva).
4. **Extracción de LSB en el canal rojo:** tomando el bit menos significativo (`px & 1`) de cada byte del canal rojo (`row0[0::3]`) y agrupándolos de 8 en 8 en orden MSB-first, los primeros dos bytes resultan ser `\x00\x1d` (longitud `0x1d = 29` en big-endian de 16 bits), seguidos inmediatamente por los 29 bytes ASCII de la flag.

## Procedimiento reproducible

Descomprimir el paquete y ejecutar el script en Python estándar (sin dependencias externas):

```bash
unzip -o er-card.zip
python3 - <<'EOF'
import struct
import zlib

with open("frame_060v3.png", "rb") as f:
    png = f.read()

assert png[:8] == b"\x89PNG\r\n\x1a\n", "No es un PNG válido"

pos = 8
idat = bytearray()
width = height = bit_depth = color_type = None

while pos < len(png):
    length, ctype = struct.unpack(">I4s", png[pos:pos + 8])
    chunk_data = png[pos + 8:pos + 8 + length]
    if ctype == b"IHDR":
        width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk_data[:10])
    elif ctype == b"IDAT":
        idat.extend(chunk_data)
    elif ctype == b"IEND":
        break
    pos += 12 + length

print(f"Dimensiones: {width}x{height}, bit_depth={bit_depth}, color_type={color_type}")

raw = zlib.decompress(bytes(idat))
stride = 1 + width * 3
row0_filter = raw[0]
row0 = bytearray(raw[1:stride])

if row0_filter == 1:  # Filtro Sub, si aplicara
    for i in range(3, len(row0)):
        row0[i] = (row0[i] + row0[i - 3]) & 0xFF

# Extraer LSB del canal rojo (índice 0 de cada terna RGB) en orden MSB-first
bits = [px & 1 for px in row0[0::3]]
payload = bytes(
    int("".join(str(b) for b in bits[i:i + 8]), 2)
    for i in range(0, len(bits) - 7, 8)
)

msg_len = struct.unpack(">H", payload[:2])[0]
flag = payload[2:2 + msg_len].decode("ascii")
print("Longitud declarada:", msg_len)
print("Flag:", flag)
EOF
```

## Resultado

`HVM{92b15cbe6d8f4185368e9100}`

## Lecciones aprendidas

- En esteganografía LSB sobre imágenes sin pérdida (PNG), el canal rojo de la primera fila suele ser el punto de inserción más común y puede inspeccionarse directamente parseando los chunks `IHDR` e `IDAT`.
- Es frecuente anteponer un encabezado de longitud (en este caso, 2 bytes big-endian `\x00\x1d`) para delimitar el mensaje oculto frente al ruido posterior de la imagen.
