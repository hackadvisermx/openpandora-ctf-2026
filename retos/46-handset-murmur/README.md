# 46 — Handset Murmur

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 91  

## Objetivo

Decodificar el mensaje oculto en la señal de audio `handset_loop_142.wav`.

## Análisis paso a paso

1. **Propiedades del archivo WAV:**
   `handset_loop_142.wav` es un audio mono (`1` canal), PCM de 16 bits (`sampwidth = 2`), muestreado a `8000 Hz`, con `137,600` muestras (`17.2` segundos).

2. **Análisis de envolvente RMS:**
   Calculando la amplitud RMS en ventanas consecutivas de `5 ms` (`40` muestras a `8000 Hz`) y binarizando con un umbral del `25%` respecto al máximo RMS, la señal se descompone en pulsos de encendido/apagado compatibles con código Morse estándar con unidad base de `80 ms`:
   - Punto (`.`): ~`80 ms` (`<= 160 ms`)
   - Raya (`-`): ~`240 ms` (`> 160 ms`)
   - Separación entre letras: `>= 160 ms` (`2` unidades)
   - Separación entre palabras: `>= 480 ms` (`6` unidades)

3. **Secuencia Morse extraída:**
   ```text
   .-. . ...- . .-. ... . -.. / -... .- -. -.. .--. .- ... ... / -- ..- .-. -- ..- .-.
   ```
   Al traducir la secuencia se obtiene el texto `REVERSED BANDPASS MURMUR`, que en el formato de flag de la competición corresponde a `HVM{reversed_bandpass_murmur}`.

## Procedimiento reproducible

1. Ejecutar el siguiente script en Python (usando únicamente la biblioteca estándar `wave`, `struct` y `math`) para calcular la envolvente RMS de `handset_loop_142.wav`, segmentar los pulsos y decodificar el código Morse:

```python
#!/usr/bin/env python3
import math
import struct
import wave

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
}

with wave.open("handset_loop_142.wav", "rb") as w:
    sr = w.getframerate()
    raw = w.readframes(w.getnframes())

samples = struct.unpack(f"<{len(raw) // 2}h", raw)
win = int(sr * 0.005)  # ventanas de 5 ms (40 muestras a 8000 Hz)
rms = [
    math.sqrt(sum(s * s for s in samples[i:i + win]) / win)
    for i in range(0, len(samples), win)
]

thr = max(rms) * 0.25
bits = [1 if r > thr else 0 for r in rms]

runs = []
cur, cnt = bits[0], 0
for b in bits:
    if b == cur:
        cnt += 1
    else:
        runs.append((cur, cnt))
        cur, cnt = b, 1
runs.append((cur, cnt))

unit = 80  # ms
tokens, cur_char = [], []
for val, cnt in runs:
    ms = cnt * 5
    if val == 1:
        cur_char.append("-" if ms > 2 * unit else ".")
    else:
        if ms >= 6 * unit:
            if cur_char:
                tokens.append("".join(cur_char))
                cur_char = []
            tokens.append("/")
        elif ms >= 2 * unit:
            if cur_char:
                tokens.append("".join(cur_char))
                cur_char = []
if cur_char:
    tokens.append("".join(cur_char))

decoded = "".join(" " if t == "/" else MORSE[t] for t in tokens).strip()
print("Morse:", " ".join(tokens).strip("/ "))
print("Texto:", decoded)
print(f"HVM{{{decoded.lower().replace(' ', '_')}}}")
```

## Resultado

`HVM{reversed_bandpass_murmur}`

## Lecciones aprendidas

- En señales de audio con modulación de amplitud (OOK / Morse), calcular la envolvente RMS por ventanas cortas (`5 ms`) y aplicar codificación *run-length* permite extraer automáticamente puntos, rayas y pausas sin necesidad de inspección visual en un espectrograma.
