# 49 — owl-in-the-room-tone

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 94  

## Objetivo

Demodular la ráfaga FSK (780 Hz / 1170 Hz, 20 ms/bit) contenida en `c01_roomtone_event_open_01.wav` para recuperar la flag.

## Análisis paso a paso

1. **Parámetros de la señal de audio:** El archivo `c01_roomtone_event_open_01.wav` es un audio PCM de 16 bits mono con frecuencia de muestreo $f_s = 8000\text{ Hz}$.
2. **Ventana temporal de la transmisión FSK:** La ráfaga comienza en $t = 0.10\text{ s}$ (muestra $0.10 \times 8000 = 800$). Cada bit tiene una duración de $20\text{ ms}$, lo que equivale exactamente a $0.020 \times 8000 = 160\text{ muestras}$ por símbolo.
3. **Detección de frecuencias mediante DFT:** Para cada ventana de 160 muestras se calcula la energía espectral en las dos frecuencias portadoras:
   - $f_0 = 780\text{ Hz}$ representa el bit `0`.
   - $f_1 = 1170\text{ Hz}$ representa el bit `1`.
   Evaluando la magnitud al cuadrado de la DFT en ambas frecuencias:
   $$P(f) = \left(\sum_{i=0}^{N-1} x[i]\cos\left(\frac{2\pi f i}{f_s}\right)\right)^2 + \left(\sum_{i=0}^{N-1} x[i]\sin\left(\frac{2\pi f i}{f_s}\right)\right)^2$$
   se asigna `1` si $P(1170) > P(780)$ y `0` en caso contrario.
4. **Empaquetado de bits:** La transmisión contiene 232 bits consecutivos (29 bytes) codificados en orden **MSB-first** (el primer bit de cada octeto corresponde al bit más significativo). Al agrupar de 8 en 8 bits se obtiene la cadena ASCII de la flag.

## Procedimiento reproducible

```python
import math
import struct
import wave

def dft_power(samples, freq, sample_rate):
    omega = 2.0 * math.pi * freq / sample_rate
    re = sum(x * math.cos(omega * i) for i, x in enumerate(samples))
    im = sum(x * math.sin(omega * i) for i, x in enumerate(samples))
    return re * re + im * im

with wave.open("c01_roomtone_event_open_01.wav", "rb") as wf:
    sr = wf.getframerate()          # 8000 Hz
    n_frames = wf.getnframes()
    pcm = struct.unpack("<" + "h" * n_frames, wf.readframes(n_frames))

start_sample = int(0.10 * sr)       # 800
win_size = int(0.020 * sr)          # 160 muestras (20 ms)
num_bytes = 29

bits = []
for bit_idx in range(num_bytes * 8):
    seg = pcm[start_sample + bit_idx * win_size : start_sample + (bit_idx + 1) * win_size]
    p0 = dft_power(seg, 780, sr)
    p1 = dft_power(seg, 1170, sr)
    bits.append("1" if p1 > p0 else "0")

flag = bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8)).decode("ascii")
print("Flag:", flag)
```

## Resultado

`HVM{ac1de29b54ecc76f743b8233}`

## Lecciones aprendidas

- En modulaciones FSK binarias con tasa de baudios conocida, la evaluación puntual de la DFT (o el algoritmo de Goertzel) en las dos frecuencias portadoras permite demodular sin necesidad de calcular una FFT completa ni depender de librerías externas.
- Verificar el alineamiento temporal inicial (`0.10 s`) y el orden de bits (`MSB-first` frente a `LSB-first`) es determinante para reconstruir correctamente los bytes.
