# 57 — valentines-day

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 19  

## Objetivo

Descifrar `ct.txt` usando el inicio conocido `intro.txt` (cifrado Vigenère con clave de 161 caracteres).

## Solución

Alineando los 106 caracteres alfabéticos de `intro.txt` con `ct.txt` se recupera el prefijo de la clave (`nevergonnagiveyouup...`). La línea 12 (`NJZ{e0s3y_4z3_m3h_a1db3lh_4e3_x00}`) cae en los índices `5..20` mod `161` (`gonnagiveyouupne`), ya conocidos, revelando directamente la flag.

## Resultado

`HVM{r0s3s_4r3_r3d_c1ph3rs_4r3_t00}`
