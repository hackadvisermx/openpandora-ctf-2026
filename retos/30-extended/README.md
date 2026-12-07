# 30 — extended

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 53  

## Objetivo

Invertir la transformación aplicada por `gen.py` sobre la flag original para generar `chall.txt` y recuperar el texto plano.

## Análisis paso a paso

1. **Lectura de `gen.py`:**
   El script generador procesa cada carácter `c` de `flag` de la siguiente manera:
   ```python
   o = bin(ord(c))[2:].zfill(8)
   for i in range(8):
       if o[i] == "0":
           o = o[:i] + "1" + o[i + 1 :]
           break
   extended_flag += chr(int(o, 2))
   ```
   Finalmente codifica `extended_flag` en `iso8859-1` y lo escribe en `chall.txt` (61 bytes).

2. **Análisis bit a bit de la transformación:**
   Todo carácter ASCII imprimible cumple $0 \le \text{ord}(c) < 128$, por lo que su representación binaria de 8 bits siempre comienza con `'0'` en el bit más significativo (`o[0] == '0'`).
   En consecuencia, el bucle de `gen.py` se detiene siempre en `i = 0` y cambia únicamente el bit más significativo (MSB, `0x80`) de `0` a `1`:
   $$b_{\text{out}} = b_{\text{in}} \mid \text{0x80}$$
   La codificación `iso8859-1` (Latin-1) mapea directamente los puntos de código `0..255` a bytes `0x00..0xFF` sin alteración.

3. **Inversión:**
   Para recuperar cada carácter ASCII original basta con limpiar el bit más significativo de cada byte de `chall.txt`:
   $$b_{\text{in}} = b_{\text{out}} \mathbin{\&} \text{0x7f}$$

## Procedimiento reproducible

Script en Python (`solve.py`):

```python
with open("chall.txt", "rb") as f:
    data = f.read()

flag = bytes(b & 0x7F for b in data).decode("ascii")
print("Longitud:", len(data))
print("Flag:", flag)
```

Ejecución:

```bash
python3 solve.py
```

## Resultado

`lactf{Funnily_Enough_This_Looks_Different_On_Mac_And_Windows}`

## Lecciones aprendidas

- En ASCII estándar (7 bits), el bit más significativo es siempre `0`; cualquier transformación que lo active (`| 0x80`) desplaza los caracteres al rango `0x80..0xFF` (ISO-8859-1 / Windows-1252 / MacRoman), cuya interpretación visual varía según el sistema operativo.
- Comprender la invariante de entrada (`ord(c) < 128`) simplifica la inversión a una única operación de máscara (`& 0x7F`).
