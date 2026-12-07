# 13 — lazy-bigrams

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 30  

## Objetivo

Descifrar `ct.txt`, donde la flag se codificó dos veces con el alfabeto fonético OTAN y luego se aplicó una sustitución biyectiva por bigramas.

## Solución

Aprovechando que el texto plano solo puede estar formado por concatenaciones de palabras del alfabeto fonético OTAN (y comienza por `lactf{`), una búsqueda con backtracking (DFS) imponiendo la biyección de bigramas reconstruye la flag completa de forma única.

## Resultado

`lactf{n0t_r34lly_4_b1gr4m_su8st1tu7ion_bu7_1_w1ll_tak3_1t_f0r_n0w}`
