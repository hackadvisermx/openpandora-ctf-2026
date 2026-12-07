# 23 — closed

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 45  

## Objetivo

Inspeccionar el archivo PNG `1D8CF3F1-0427-4ED2-86C0-E40A064D5345.png` para localizar y extraer el mensaje oculto.

## Análisis paso a paso

1. **Estructura de archivos PNG:**
   Un archivo PNG comienza con la firma de 8 bytes (`89 50 4E 47 0D 0A 1A 0A`) seguida de una secuencia de *chunks* (`longitud` de 4 bytes big-endian, `tipo` de 4 bytes ASCII, `datos` y `CRC` de 4 bytes). Los *chunks* textuales (`tEXt`, `iTXt`, `zTXt`) suelen almacenar metadatos o comentarios sin alterar los píxeles de la imagen.

2. **Inspección de *chunks* de texto:**
   Al recorrer los *chunks* del PNG (o ejecutar `exiftool` / `strings`), se encuentra un *chunk* `tEXt` con la clave `Description` y el valor:
   ```text
   Closed for good. What the rock was keeping: HVM{d00r_w4s_n3v3r_l0ck3d}
   ```
   que contiene directamente la flag.

## Procedimiento reproducible

Script autocontenido en Python para recorrer los *chunks* del PNG e imprimir todos los bloques `tEXt`, `iTXt` y `zTXt`:

```python
import struct

filename = "1D8CF3F1-0427-4ED2-86C0-E40A064D5345.png"

with open(filename, "rb") as f:
    sig = f.read(8)
    assert sig == b"\x89PNG\r\n\x1a\n", "No es un PNG válido"

    while True:
        hdr = f.read(8)
        if len(hdr) < 8:
            break
        length, ctype = struct.unpack(">I4s", hdr)
        data = f.read(length)
        _crc = f.read(4)

        if ctype in (b"tEXt", b"iTXt", b"zTXt"):
            print(f"[{ctype.decode()}] {data.decode('utf-8', errors='replace')}")
        if ctype == b"IEND":
            break
```

Ejecución (o alternativa rápida con `exiftool`):

```bash
python3 solve.py
# o bien:
exiftool -Description 1D8CF3F1-0427-4ED2-86C0-E40A064D5345.png
```

## Resultado

`HVM{d00r_w4s_n3v3r_l0ck3d}`

## Lecciones aprendidas

- El análisis estructural de los *chunks* de un PNG (`tEXt`, `iTXt`, `zTXt`) es una comprobación rápida y determinista que debe realizarse antes de aplicar técnicas de esteganografía sobre los píxeles (como LSB).
