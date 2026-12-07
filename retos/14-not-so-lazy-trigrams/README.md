# 14 — not-so-lazy-trigrams

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 31  

## Objetivo

Descifrar `ct.txt`, generado con una sustitución por trigramas construida como producto cartesiano de tres permutaciones independientes (`shufflei`, `shufflej`, `shufflek`).

## Solución

Dado que cada posición `i % 3` de las letras alfabéticas usa su propia sustitución monoalfabética independiente y se conserva la puntuación, el cifrado equivale a 3 sustituciones monoalfabéticas en paralelo. Usando el crib `zjlel` → `lactf` al final del texto y optimización por hill-climbing con diccionario inglés se recupera el texto y la flag.

## Resultado

`lactf{still_too_lazy_to_write_a_plaintext_so_heres_a_random_wikipedia_article}`
