# 90 — tape-vm

- **Categoría:** `rev`
- **Puntos:** `350`
- **ID CTFd:** `102`

## Objetivo

Analizar el binario `c09_pandora_tape_event_open_01.pcut` (formato `PCUTVM01`), identificar sus cuatro instrucciones de máquina virtual y ejecutar las 120 operaciones en sentido inverso sobre el búfer objetivo para recuperar la entrada maestra original.

## Análisis paso a paso

1. **Estructura del formato binario `PCUTVM01` (400 bytes):**
   - Bytes `0..7`: cabecera mágica `PCUTVM01`.
   - Bytes `8..9`: longitud del búfer objetivo (`uint16` *little-endian* = `29` bytes).
   - Byte `10`: número de instrucciones (`uint8` = `120`).
   - Bytes `11..370`: `120` instrucciones de ancho fijo de 3 bytes `(op, a, b)`.
   - Bytes `371..399`: búfer objetivo final de `29` bytes.

2. **Identificación de los 4 *opcodes* biyectivos:**
   - `op = 1`: `ADD` modular por byte (`buf[a] = (buf[a] + b) & 0xFF`).
   - `op = 2`: `XOR` por byte (`buf[a] ^= b`).
   - `op = 3`: rotación izquierda de 8 bits (`buf[a] = rol8(buf[a], b)`).
   - `op = 4`: intercambio de bytes (`buf[a], buf[b] = buf[b], buf[a]`).

3. **Inversión de la cinta:**
   Como cada instrucción es invertible (`SUB`, `XOR`, `ROR`, `SWAP`), recorrer las 120 instrucciones en orden inverso desde el búfer objetivo reconstruye exactamente la bandera original y puede comprobarse ejecutando la VM hacia adelante.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` junto a `c09_pandora_tape_event_open_01.pcut`:

```python
#!/usr/bin/env python3
import struct
from pathlib import Path


def rol8(x: int, r: int) -> int:
    return ((x << r) | (x >> (8 - r))) & 0xFF


def ror8(x: int, r: int) -> int:
    return ((x >> r) | (x << (8 - r))) & 0xFF


def parse_pcut(path: Path) -> tuple[list[tuple[int, int, int]], bytes]:
    data = path.read_bytes()
    if data[:8] != b"PCUTVM01":
        raise ValueError(f"Unexpected magic: {data[:8]!r}")

    buf_len, num_insns = struct.unpack_from("<HB", data, 8)
    tape_start = 11
    tape_end = tape_start + num_insns * 3
    if len(data) != tape_end + buf_len:
        raise ValueError(
            f"Unexpected file size {len(data)}, expected {tape_end + buf_len}"
        )

    insns = [
        tuple(data[tape_start + 3 * i : tape_start + 3 * (i + 1)])
        for i in range(num_insns)
    ]
    target = data[tape_end:]
    return insns, target


def forward_vm(buf: bytearray, insns: list[tuple[int, int, int]]) -> bytearray:
    state = bytearray(buf)
    for op, a, b in insns:
        if op == 1:
            state[a] = (state[a] + b) & 0xFF
        elif op == 2:
            state[a] ^= b
        elif op == 3:
            state[a] = rol8(state[a], b)
        elif op == 4:
            state[a], state[b] = state[b], state[a]
        else:
            raise ValueError(f"Unknown opcode: {op}")
    return state


def reverse_vm(target: bytes, insns: list[tuple[int, int, int]]) -> bytearray:
    state = bytearray(target)
    for op, a, b in reversed(insns):
        if op == 1:
            state[a] = (state[a] - b) & 0xFF
        elif op == 2:
            state[a] ^= b
        elif op == 3:
            state[a] = ror8(state[a], b)
        elif op == 4:
            state[a], state[b] = state[b], state[a]
        else:
            raise ValueError(f"Unknown opcode: {op}")
    return state


def main() -> None:
    pcut_path = Path(__file__).with_name("c09_pandora_tape_event_open_01.pcut")
    insns, target = parse_pcut(pcut_path)

    recovered = reverse_vm(target, insns)
    assert forward_vm(recovered, insns) == target, "Forward verification failed"

    print(recovered.decode("ascii"))


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{872e8e634afb74b7a7f2eb11}`

## Lecciones aprendidas

- En máquinas virtuales basadas en permutaciones y transformaciones biyectivas sobre un arreglo de tamaño fijo, verificar que la ejecución directa sobre la entrada recuperada reproduce el búfer objetivo garantiza al 100 % la validez de la inversión.
