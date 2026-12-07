# 62 — endians

**Categoría:** misc  
**Puntos:** 150  
**ID CTFd:** 36  

## Objetivo

Invertir la recodificación UTF-16 con intercambio de endianness aplicada en `chall.txt` para recuperar la flag original en ASCII.

## Análisis paso a paso

1. Al inspeccionar `gen.py` se observa el flujo de transformación:
   ```python
   text = "lactf{REDACTED}"
   endian = text.encode(encoding="???").decode(encoding="???")
   with open("chall.txt", "wb") as file:
       file.write(endian.encode())
   ```
2. El archivo `chall.txt` contiene 56 caracteres Unicode en el bloque CJK Unified Ideographs (`氀愀挀琀昀笀...`). Como una cadena ASCII de longitud par (56 bytes) tiene exactamente $56 / 2 = 28$ pares de bytes... espera: `chall.txt` tiene 56 caracteres CJK (168 bytes en UTF-8), lo que corresponde a $56 \times 2 = 112$ bytes en UTF-16. Eso implica que la cadena original tiene 56 caracteres ASCII (56 bytes), que al codificarse en UTF-16 ocupan $56 \times 2 = 112$ bytes.
3. En UTF-16BE, cada carácter ASCII `0xXX` se representa como `0x00 0xXX`. Por ejemplo, `'l'` (`0x6c`) y `'a'` (`0x61`) se codifican como `00 6c 00 61`.
4. Si esa secuencia de bytes se decodifica erróneamente como UTF-16LE (little-endian), cada par `00 XX` se interpreta como el punto de código `U+XX00`. Para `'l'` (`0x6c`), `U+6C00` corresponde al carácter `氀`; para `'a'` (`0x61`), `U+6100` corresponde a `愀`.
5. Por lo tanto, la transformación aplicada en `gen.py` fue `text.encode("utf-16-be").decode("utf-16-le")`, y su resultado se guardó en UTF-8 en `chall.txt`.
6. Para revertir el proceso basta con leer el texto de `chall.txt`, codificarlo en `utf-16-le` (recuperando los bytes `00 6c 00 61 ...`) y decodificarlo en `utf-16-be`.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
with open("chall.txt", "r", encoding="utf-8") as f:
    data = f.read().strip()

flag = data.encode("utf-16-le").decode("utf-16-be")
print(flag)
EOF
```

## Resultado

`lactf{1_sur3_h0pe_th1s_d0es_n0t_g3t_l0st_1n_translati0n!}`

## Lecciones aprendidas

- Interpretar bytes UTF-16BE como UTF-16LE desplaza el byte significativo ASCII al byte alto de cada unidad de 16 bits, proyectando texto latino al rango CJK (`U+2000`–`U+7E00`).
- Cuando una transformación de codificación es biyectiva sobre el rango de bytes generado (como UTF-16 sin pares subrogados inválidos), basta con aplicar el par `(encode, decode)` en orden inverso.
