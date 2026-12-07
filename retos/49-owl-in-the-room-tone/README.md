# 49 — owl-in-the-room-tone

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 94  

## Objetivo

Demodular la ráfaga FSK (780 Hz / 1170 Hz, 20 ms/bit) en `c01_roomtone_event_open_01.wav`.

## Solución

A partir de `0.10s` (muestra 800 a 8000 Hz), se evalúa la magnitud DFT a 780 Hz (`0`) y 1170 Hz (`1`) en ventanas consecutivas de 160 muestras (20 ms) durante 232 bits (29 bytes) en orden MSB-first, recuperando la flag ASCII.

## Resultado

`HVM{ac1de29b54ecc76f743b8233}`
