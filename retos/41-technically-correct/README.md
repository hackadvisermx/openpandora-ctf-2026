# 41 — technically-correct

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 71  

## Objetivo

Analizar el binario ELF malformado `technically_correct` y recuperar la entrada aceptada en `argv[1]`.

## Solución

1. La cabecera `e_ident` declara `EI_CLASS=1` (ELF32) y `EI_DATA=2` (big-endian) para confundir analizadores estándar, pero el resto de la cabecera es ELF64 little-endian válido con `e_phoff=0x3a` y 61 segmentos `PT_LOAD`.
2. El punto de entrada (`0x5c7d084c137`) descifra con XOR (`0x8ffc28c0c4a451f7`) `0x14` QWORDs y tras comprobar `ptrace` recorre `argv[1]` carácter a carácter como un autómata sobre punteros a las páginas `PT_LOAD`, exigiendo alcanzar `0x7038fc00be0`.
3. Mapeando las 61 páginas en Python y haciendo BFS desde `0xf84bc1f88e8` hasta `0x7038fc00be0` se obtiene la cadena única.

## Resultado

`lactf{i_l0v3_l1nux_elf_p4rs1ng}`
