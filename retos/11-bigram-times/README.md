# 11 — bigram-times

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 28  
**Archivo(s):** `chall.py`

## Objetivo

Invertir el cifrado por bigramas definido en `chall.py` sobre un alfabeto de 68 caracteres (aritmética modular con primo 67) para descifrar la cadena `lmmuu8e0GRtbEstbGDb{RGQ59cfE8HKO`.

## Análisis paso a paso

1. **Reducción del espacio de búsqueda:** en un cifrado por bloques de 2 caracteres (bigramas) sobre un alfabeto de tamaño $N = 68$, el número total de bigramas posibles es únicamente:
   $$68^2 = 4624$$
   Dado que cada bigrama se cifra de forma independiente (sin encadenamiento ni estado entre bloques), la función de cifrado $E(b)$ puede tabularse por completo en milisegundos.
2. **Precomputación de preimágenes:** para cada bigrama $b \in \Sigma^2$, se evalúa $c = E(b)$ y se construye un diccionario inverso `inv[c].append(b)` que agrupa todas las posibles preimágenes de cada bigrama cifrado (puede haber colisiones si la función modular con primo 67 no es estrictamente biyectiva sobre los 68 símbolos).
3. **Filtrado y reconstrucción de la flag:**
   - La cadena cifrada `lmmuu8e0GRtbEstbGDb{RGQ59cfE8HKO` tiene 32 caracteres (16 bigramas).
   - Se descartan las preimágenes correspondientes a `not_the_flag` proporcionadas en `chall.py`.
   - Sabiendo que la flag comienza por `HVM{` (bigramas `HV` y `M{`) y contiene caracteres legibles, se selecciona la combinación válida en cada posición hasta reconstruir la flag completa.

## Procedimiento reproducible

A partir de la función `encrypt_bigram(b)` y el diccionario `not_the_flag` de `chall.py`, el siguiente esquema en Python invierte todos los bigramas posibles:

```python
from collections import defaultdict
import itertools

ct = "lmmuu8e0GRtbEstbGDb{RGQ59cfE8HKO"
ct_bigrams = [ct[i:i+2] for i in range(0, len(ct), 2)]

# Usando `alphabet` (68 caracteres) y `encrypt_bigram` de chall.py:
# inv = defaultdict(list)
# for a in alphabet:
#     for b in alphabet:
#         inv[encrypt_bigram(a + b)].append(a + b)
#
# candidates = [inv[cb] for cb in ct_bigrams]
# Se filtran los prefijos ("HV", "M{") y se descartan `not_the_flag`
# para imprimir las combinaciones legibles:
# for combo in itertools.product(*candidates):
#     print("".join(combo))
```

## Resultado

`HVM{tw0_by_tw0_th3_b1gr4ms_f4ll}`

## Lecciones aprendidas

- Un cifrado por bloques pequeños sin modo de operación (equivalente a ECB con bloques de 2 caracteres) y un alfabeto reducido ($68^2 = 4624$ entradas) es completamente invertible por tabla de búsqueda (*lookup table*).
- Incluso si la transformación matemática interna no es biyectiva (módulo 67 sobre 68 símbolos), el número reducido de colisiones se resuelve fácilmente mediante restricciones de formato (`HVM{...}`) y legibilidad.
