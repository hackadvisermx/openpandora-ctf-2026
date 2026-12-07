# 03 — The ER Card

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 4  

## Objetivo

Extraer el mensaje oculto en el borde superior de `frame_060v3.png` (`640x360`, RGB 8-bit).

## Solución

Al descomprimir los chunks `IDAT` y reconstruir los filtros PNG de la fila 0, el bit menos significativo (LSB) del canal rojo (`ch0`) contiene directamente la flag tras dos bytes nulos/longitud (`\x00\x1d`):

```python
# Extraer LSB del canal R en la fila 0 (orden MSB-first)
bits = [px & 1 for px in row0[0::3]]
bs = bytes(int("".join(str(b) for b in bits[i:i+8]), 2) for i in range(0, len(bits)-7, 8))
```

## Resultado

`HVM{92b15cbe6d8f4185368e9100}`
