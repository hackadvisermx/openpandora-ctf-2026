# 77 — lantern-clockwork

- **Categoría:** `crypto`
- **Puntos:** `250`
- **ID CTFd:** `98`

## Objetivo

Recuperar la bandera descifrando el campo `ciphertext_hex` del archivo `c05_lantern_clockwork_event_open_01.json`, generado mediante un cifrado de flujo basado en un **LFSR** (*Linear Feedback Shift Register*) de 16 bits cuyo polinomio de retroalimentación (`taps_mask_hex`) y cabecera conocida (`known_header_ascii`) son públicos.

## Análisis paso a paso

1. **Inspección de los parámetros del reto:**
   El archivo `c05_lantern_clockwork_event_open_01.json` proporciona:
   - `taps_mask_hex`: la máscara de *taps* del registro de desplazamiento de 16 bits.
   - `known_header_ascii`: los primeros bytes conocidos del texto plano (cabecera ASCII de al menos 2 bytes).
   - `ciphertext_hex`: el texto cifrado completo en hexadecimal.

2. **Ataque de texto plano conocido (Known-Plaintext Attack) sobre LFSR de 16 bits:**
   En cada iteración de byte, el LFSR extrae 8 bits de salida (`s & 1`) y los empaqueta en orden **MSB-first** dentro del byte de *keystream*, actualizando el estado en cada bit con `fb = popcount(s & taps_mask) & 1` y `s = (s >> 1) | (fb << 15)`.
   Como cada bit de salida inicial corresponde directamente al bit `i` del estado inicial `s0` (`out_bit_i = (s0 >> i) & 1` para `i = 0..15`), los primeros 2 bytes del *keystream* contienen exactamente los 16 bits del estado inicial `s0`.

3. **Recuperación de `s0` y descifrado completo:**
   Calculando `k0 = ciphertext[0] ^ known_header[0]` y `k1 = ciphertext[1] ^ known_header[1]` y extrayendo sus bits en orden MSB-first, reconstruimos `s0`. Con `s0` y `taps_mask` generamos el *keystream* completo y aplicamos XOR contra `ciphertext` para obtener la bandera.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` en el mismo directorio que `c05_lantern_clockwork_event_open_01.json`:

```python
#!/usr/bin/env python3
import json
from pathlib import Path


def lfsr_keystream(state: int, taps_mask: int, num_bytes: int) -> bytes:
    out = bytearray()
    s = state
    for _ in range(num_bytes):
        byte = 0
        for _ in range(8):
            out_bit = s & 1
            fb = (s & taps_mask).bit_count() & 1
            s = (s >> 1) | (fb << 15)
            byte = (byte << 1) | out_bit  # MSB-first per byte
        out.append(byte)
    return bytes(out)


def recover_initial_state(known_header: bytes, ciphertext: bytes) -> int:
    # Los primeros 2 bytes de keystream entregan 16 bits (MSB-first por byte)
    k0 = ciphertext[0] ^ known_header[0]
    k1 = ciphertext[1] ^ known_header[1]
    bits = []
    for k in (k0, k1):
        for shift in range(7, -1, -1):
            bits.append((k >> shift) & 1)
    # out_bit_i = (s0 >> i) & 1
    state = 0
    for i, b in enumerate(bits):
        state |= b << i
    return state


def main() -> None:
    data_path = Path(__file__).parent / "c05_lantern_clockwork_event_open_01.json"
    data = json.loads(data_path.read_text())

    header = data["known_header_ascii"].encode("ascii")
    taps_mask = int(data["taps_mask_hex"], 16)
    ct = bytes.fromhex(data["ciphertext_hex"])

    s0 = recover_initial_state(header, ct)
    ks = lfsr_keystream(s0, taps_mask, len(ct))
    pt = bytes(c ^ k for c, k in zip(ct, ks))

    assert pt.startswith(header), f"Header mismatch: {pt[:len(header)]!r}"
    print(f"Recovered initial state: 0x{s0:04x} ({s0})")
    print(f"Plaintext: {pt.decode('utf-8')}")


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{c70edaeafcf917e428f609c1}`

## Lecciones aprendidas

- Un LFSR simple sin función de filtrado no lineal ni combinación de múltiples registros es completamente vulnerable a un ataque de texto plano conocido (*Known-Plaintext Attack*): conocer apenas $n$ bits consecutivos del *keystream* basta para recuperar el estado interno completo de $n$ bits.
- Al invertir el empaquetado de bits de un generador de flujo, es fundamental verificar el orden de los bits (*MSB-first* vs *LSB-first*) dentro de cada byte.
