# 64 — ooo

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 58  

## Objetivo

Desofuscar `ooo.py` (homoglifos Unicode de la letra `o`) y recuperar la flag.

## Solución

Al mapear los identificadores Unicode (cirílico `о`, griego `ο` con acentos/espíritus, armenio `օ`, latinos `ỏ`, `ơ`, `ó`, `ȯ`, `ö`), la comprobación se reduce a `ord(guess[i]) + ord(guess[i+1]) == target[i]` para `i = 0..26` (con `target[27] = 241`). Partiendo de `H` (`HVM{`) se recuperan todos los caracteres.

## Resultado

`HVM{4ll_th3_0s_4r3_d1ff3r3nt}`
