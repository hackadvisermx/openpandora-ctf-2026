# 46 — Handset Murmur

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 91  

## Objetivo

Decodificar el mensaje en puntos/rayas contenido en `handset_loop_142.wav`.

## Solución

Al calcular la envolvente RMS en ventanas de 5 ms sobre `handset_loop_142.wav` (8000 Hz, PCM 16-bit), los pulsos siguen código Morse estándar (unidad de 80 ms):

```text
.-. . ...- . .-. ... . -.. / -... .- -. -.. .--. .- ... ... / -- ..- .-. -- ..- .-.
```

Decodificado: `REVERSED BANDPASS MURMUR`.

## Resultado

`HVM{reversed_bandpass_murmur}`
