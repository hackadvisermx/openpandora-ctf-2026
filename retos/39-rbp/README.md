# 39 — rbp

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 69  

## Objetivo

Recuperar la flag verificada por el binario ELF `rbp` con secciones personalizadas `.r`, `.b` y `.p`.

## Solución

1. `check` exige longitud 35, `s[34] == '}'` y verifica `s[0..5]` mediante una matriz de XOR por pares, dando `HVM{pl`.
2. Para `k = 6..33`, `check` habilita ejecución con `mprotect` en una sola de las tres secciones (`.p`, `.b`, `.r`) e invoca las tres. Las dos llamadas no ejecutables disparan `SIGSEGV`, cuyo manejador avanza `RIP` y aplica un desplazamiento César `+1` (dos veces por iteración) a las letras minúsculas acumuladas en `0x70b60`.
3. Invirtiendo la máquina de estados (`.p` para letras, `.b` para los dígitos de `30714`, `.r` para `'_'`) y los desplazamientos César contra `"eptoofirzydwhvfevzy"` se recupera la flag.

## Resultado

`HVM{plant4suns1_h7t0wd_and_rs3nt0w}`
