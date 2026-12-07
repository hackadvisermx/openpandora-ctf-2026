# 79 — ghostlog

- **Categoría:** `forensics`
- **Puntos:** `250`
- **ID CTFd:** `103`

## Objetivo

Analizar la estructura binaria de `c10_ghostlog_event_open_01.bin`, validar la integridad CRC32 de sus tramas y revertir la política de redacción sobre la trama de tipo `0xDE` para recuperar la bandera.

## Análisis paso a paso

1. **Cabecera de 32 bytes (`GHOSTLOG`, `0x00..0x1f`):**
   - `0x00..0x07` (8 bytes): firma mágica `GHOSTLOG`.
   - `0x08..0x09` (2 bytes): versión `1.0` (`0x01 0x00`).
   - `0x0a..0x0b` (2 bytes, `uint16` big-endian): número de tramas = `4`.
   - `0x0c..0x1b` (16 bytes): `seed` = `0441c920a8d7bd6ff63e7cf944b46672`.
   - `0x1c..0x1f` (4 bytes): campo reservado (`00000000`).

2. **Análisis y verificación CRC32 de las 4 tramas (desde `0x20`):**
   Cada trama sigue el formato: `type` (1 B) | `nonce` (8 B) | `length` (2 B big-endian) | `payload` (`length` B) | `crc32` (4 B big-endian sobre `type || nonce || length || payload`):
   - **Trama 0** (`type=0x01`, `crc=0xb956e9de` OK): `boot: court-recorder online; channel=OPENPANDORA_ARCADE`
   - **Trama 1** (`type=0x02`, `crc=0x6913731a` OK): `redaction-policy: type=0xDE payload is original XOR SHA256(seed||nonce||'ghostlog-redact-v1'||be32(block))`
   - **Trama 2** (`type=0xDE`, `nonce=292cd2bd96b63fce`, `len=54`, `crc=0x52ebcb1b` OK): carga redactada de 54 bytes.
   - **Trama 3** (`type=0x01`, `crc=0x38dbcf2c` OK): `seal: export complete`

3. **Reconstrucción del flujo de clave SHA-256 y descifrado de la trama `0xDE`:**
   Siguiendo la regla revelada en la Trama 1, generamos los bloques `0` y `1` (`SHA256(seed || nonce || b"ghostlog-redact-v1" || struct.pack(">I", block))`) usando la `seed` de la cabecera y el `nonce` de la Trama 2, y aplicamos XOR sobre los 54 bytes de su *payload* para obtener `cockpit-clearance-token: HVM{18b1f6977e1da5acbbc05632}`.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` junto a `c10_ghostlog_event_open_01.bin`:

```python
#!/usr/bin/env python3
import hashlib
import struct
import sys
import zlib
from pathlib import Path


def parse_ghostlog(path: Path) -> None:
    data = path.read_bytes()
    if len(data) < 32:
        raise ValueError("File too short for 32-byte GHOSTLOG header")

    magic = data[0:8]
    if magic != b"GHOSTLOG":
        raise ValueError(f"Invalid magic: {magic!r}")

    ver_major, ver_minor, frame_count = struct.unpack(">BBH", data[8:12])
    seed = data[12:28]
    reserved = data[28:32]

    print("Header:")
    print(f"  Magic   : {magic.decode('ascii')}")
    print(f"  Version : {ver_major}.{ver_minor}")
    print(f"  Frames  : {frame_count}")
    print(f"  Seed    : {seed.hex()}")
    print(f"  Reserved: {reserved.hex()}\n")

    offset = 32
    for idx in range(frame_count):
        ftype = data[offset]
        nonce = data[offset + 1 : offset + 9]
        plen = struct.unpack(">H", data[offset + 9 : offset + 11])[0]
        payload = data[offset + 11 : offset + 11 + plen]
        crc_stored = struct.unpack(">I", data[offset + 11 + plen : offset + 15 + plen])[0]
        crc_calc = zlib.crc32(data[offset : offset + 11 + plen]) & 0xFFFFFFFF

        if crc_stored != crc_calc:
            raise ValueError(
                f"Frame {idx} CRC mismatch: stored=0x{crc_stored:08x}, calc=0x{crc_calc:08x}"
            )

        print(f"Frame {idx}: type=0x{ftype:02X}, nonce={nonce.hex()}, len={plen}, crc=0x{crc_stored:08x} (OK)")
        if ftype == 0xDE:
            keystream = bytearray()
            block = 0
            while len(keystream) < plen:
                digest = hashlib.sha256(
                    seed + nonce + b"ghostlog-redact-v1" + struct.pack(">I", block)
                ).digest()
                keystream.extend(digest)
                block += 1
            decrypted = bytes(c ^ k for c, k in zip(payload, keystream))
            print(f"  Decrypted: {decrypted.decode('utf-8')}")
        else:
            print(f"  Payload  : {payload.decode('utf-8')}")

        offset += 15 + plen

    if offset != len(data):
        raise ValueError(f"Trailing bytes after {frame_count} frames: {len(data) - offset}")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("c10_ghostlog_event_open_01.bin")
    parse_ghostlog(target)
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{18b1f6977e1da5acbbc05632}`

## Lecciones aprendidas

- En formatos binarios propietarios con registros de auditoría, validar primero cabecera, longitudes y sumas de verificación (`CRC32`) garantiza que el *parser* esté alineado antes de interpretar los datos.
- Cuando la propia bitácora documenta su política de redacción con un *seed* y *nonce* públicos, la operación es reversible de forma determinista sin necesidad de fuerza bruta.
