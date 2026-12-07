# 39 — rbp

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 69  

## Objetivo

Recuperar la flag verificada por el binario ELF `rbp` con secciones personalizadas ejecutables/protegidas `.p`, `.b` y `.r` y manejo de señales `SIGSEGV`.

## Análisis paso a paso

1. **Verificación de longitud y prefijo (`s[0..5]` y `s[34]`):**
   La función `check` (`0x7123f`) calcula los primeros números primos impares (`3, 5, 7, ...`) y exige que `strlen(s) == 5 * 7 = 35`. A continuación verifica `s[0..5]` mediante una matriz de XOR por pares y el producto `0xa529552400`, lo que fija el prefijo `HVM{pl`, y comprueba `s[34] == '}'` (`0x7d`).

2. **Máquina de estados con `mprotect` y `SIGSEGV`:**
   Para cada índice `k = 6..33` (28 iteraciones):
   - Habilita permisos de ejecución (`mprotect`) únicamente sobre una de las tres secciones personalizadas: `.p` (`0x68000`), `.b` (`0x69000`) o `.r` (`0x70000`), dejando las otras dos sin permiso de ejecución.
   - Llama secuencialmente a `.p(s[k])`, `.b(s[k])` y `.r(s[k])`.
   - Las dos llamadas a secciones no ejecutables disparan `SIGSEGV`. El manejador de señal registrado con `sigaction` avanza el registro `RIP` para continuar la ejecución y aplica un desplazamiento César `+1` a todas las letras minúsculas acumuladas hasta ese momento en el búfer `0x70b60` (es decir, `+2` por iteración).

3. **Lógica de cada sección:**
   - `.p` (`0x68000`): acepta letras minúsculas `a-z`, las añade al búfer `0x70b60` y cuenta las apariciones de `{b, c, h, s, t}`. Cuando el contador alcanza `2, 8, 9` o `12`, mantiene la ejecución en `.p`; en caso contrario conmuta el estado hacia `.b`.
   - `.b` (`0x69000`): valida dígitos decimales comparándolos con `0x70874 % 10` (`30714` en orden inverso de dígitos) y conmuta hacia `.p` o `.r`.
   - `.r` (`0x70000`): valida el carácter `'_'` (`95^2 % 0x2340 != 0`) y devuelve el control a `.p`.

4. **Verificación final:**
   Al terminar las 28 iteraciones, `check` compara el contenido acumulado en `0x70b60` mediante `strcmp` contra la cadena `"eptoofirzydwhvfevzy"` en `.rodata` (`0x70628`). Invirtiendo los desplazamientos César (`+2` por cada carácter procesado desde su inserción) sobre las 19 letras se recupera la flag completa.

## Procedimiento reproducible

1. Inspeccionar las secciones personalizadas y las cadenas en `.rodata`:

```bash
objdump -h rbp
strings -n 6 rbp | grep -E "eptoofirzydwhvfevzy|extremely"
objdump -d --start-address=0x68000 --stop-address=0x680bc rbp
```

2. Verificar mediante el siguiente script en Python la correspondencia exacta entre la flag reconstruida y el objetivo `"eptoofirzydwhvfevzy"` tras simular los 28 pasos de desplazamiento César (`+2` por iteración):

```python
#!/usr/bin/env python3
target = "eptoofirzydwhvfevzy"

# Esquema de la cadena en k=6..33 tras invertir el autómata (.p / .b / .r):
# Letras en posiciones .p, dígitos de 30714 en .b y '_' en .r.
flag = "HVM{plant4suns1_h7t0wd_and_rs3nt0w}"
inner = flag[6:-1]

buf = []
for ch in inner:
    if "a" <= ch <= "z":
        buf.append(ch)
    # Dos señales SIGSEGV por iteración aplican +2 al búfer acumulado
    buf = [chr((ord(c) - ord("a") + 2) % 26 + ord("a")) for c in buf]

assert "".join(buf) == target
print("Verificado:", flag)
```

## Resultado

`HVM{plant4suns1_h7t0wd_and_rs3nt0w}`

## Lecciones aprendidas

- El uso de `mprotect` combinado con un manejador `SIGSEGV` que modifica `RIP` y muta estado global es una técnica clásica de ofuscación de flujo de control en Linux.
- Separar la lógica de validación de caracteres (`.p`, `.b`, `.r`) del efecto secundario del manejador de señales permite modelar el cifrado César acumulado de forma algebraica e invertirlo directamente.
