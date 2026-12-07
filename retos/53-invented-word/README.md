# 53 — invented-word

**Categoría:** forensics  
**Puntos:** 150  
**ID CTFd:** 5  

## Objetivo

Recuperar el mensaje oculto mediante esteganografía LSB en el archivo de audio `clip_032.wav` (extraído de `invented-no.zip`).

## Análisis paso a paso

1. **Descompresión y formato de audio:** Al descomprimir `invented-no.zip` se obtiene `clip_032.wav`, un archivo WAV PCM de 16 bits con signo (`<h`).
2. **Extracción del bit menos significativo (LSB):** Cada muestra PCM de 16 bits aporta un bit (`sample & 1`). Concatenando los LSB en orden secuencial y agrupándolos en orden **MSB-first** (el primer bit leído es el más significativo de cada byte):
   - Los primeros 16 bits forman un entero sin signo big-endian de 2 bytes: `0x001d` = `29`, que indica la longitud del mensaje oculto.
   - Los siguientes $29 \times 8 = 232$ bits codifican los 29 caracteres ASCII de la flag.

## Procedimiento reproducible

```bash
unzip -o invented-no.zip
```

```python
import struct
import wave

with wave.open("clip_032.wav", "rb") as wf:
    n_frames = wf.getnframes()
    samples = struct.unpack("<" + "h" * n_frames, wf.readframes(n_frames))

bits = [str(s & 1) for s in samples]
msg_len = int("".join(bits[:16]), 2)
flag_bytes = bytes(
    int("".join(bits[16 + 8 * i : 16 + 8 * (i + 1)]), 2)
    for i in range(msg_len)
)
print(f"Longitud declarada: {msg_len}")
print("Flag:", flag_bytes.decode("ascii"))
```

## Resultado

`HVM{52a615c4fec2550807ef1033}`

## Lecciones aprendidas

- La esteganografía LSB en audio PCM sin compresión es directamente reversible leyendo el bit menos significativo de cada muestra en el orden temporal del flujo.
- Es habitual anteponer una cabecera de longitud (en este caso de 16 bits big-endian) para delimitar exactamente dónde termina la carga útil dentro del portador.
