# 40 — shattered-memories

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 70  

## Objetivo

Reconstruir la flag de 40 caracteres fragmentada en el binario ELF `shattered-memories`.

## Análisis paso a paso

1. **Verificación de longitud:**
   En `main` (`0x121c`), el binario lee hasta `0x80` bytes con `fgets`, elimina el salto de línea con `strip_newline` (`0x11e9`) y comprueba que `strlen(input) == 0x28` (`40` caracteres).

2. **Comparación por bloques desordenados:**
   A continuación inicializa un contador de aciertos en `-0x94(%rbp) = 0` y ejecuta cinco llamadas a `strncmp(input + offset, fragmento, 8)` en orden no secuencial:
   - `input + 0x08` contra `0x2061`: `"d_th3_m3"`
   - `input + 0x20` contra `0x206a`: `"0g3th3r}"`
   - `input + 0x18` contra `0x2073`: `"4ck_up_t"`
   - `input + 0x00` contra `0x207c`: `"HVM{glu3"`
   - `input + 0x10` contra `0x2085`: `"m0r13s_b"`

3. **Reensamblado:**
   Ordenando los cinco fragmentos según su desplazamiento (`0x00`, `0x08`, `0x10`, `0x18`, `0x20`) se reconstruye la flag completa de 40 bytes.

## Procedimiento reproducible

1. Inspeccionar las llamadas a `strncmp` en `main` y las cadenas en `.rodata`:

```bash
objdump -d --start-address=0x12a1 --stop-address=0x13a0 shattered-memories
```

2. Ejecutar el siguiente script en Python para leer los cinco fragmentos directamente desde `.rodata` (offsets `0x2061`, `0x206a`, `0x2073`, `0x207c`, `0x2085`) y ordenarlos por su desplazamiento en la entrada:

```python
#!/usr/bin/env python3
with open("shattered-memories", "rb") as f:
    data = f.read()

chunks = {
    0x08: data[0x2061:0x2069].decode(),
    0x20: data[0x206A:0x2072].decode(),
    0x18: data[0x2073:0x207B].decode(),
    0x00: data[0x207C:0x2084].decode(),
    0x10: data[0x2085:0x208D].decode(),
}

flag = "".join(chunks[off] for off in sorted(chunks))
print(flag)
```

## Resultado

`HVM{glu3d_th3_m3m0r13s_b4ck_up_t0g3th3r}`

## Lecciones aprendidas

- Un binario no necesita cifrar los fragmentos de una flag para ocultarla de una lectura lineal con `strings`: basta con desordenar las comparaciones `strncmp` y observar el desplazamiento (`addq $offset, %rax`) aplicado al puntero de entrada.
