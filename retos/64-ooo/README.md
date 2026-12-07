# 64 — ooo

**Categoría:** rev  
**Puntos:** 150  
**ID CTFd:** 58  

## Objetivo

Desofuscar `ooo.py`, escrito mediante homoglifos Unicode de la letra `o`, para reconstruir la lógica de validación y obtener la flag.

## Análisis paso a paso

1. Python 3 permite identificadores Unicode (PEP 3131). En `ooo.py`, tanto las funciones auxiliares como las variables y la lista objetivo utilizan distintos caracteres visualmente similares a la `o` (cirílico `о`, griego `ο` con acentos y espíritus `ὀ`, `ὸ`, `ὄ`, `ὂ`, `ὁ`, `ό`, `ὃ`, armenio `օ`, y latinos `ỏ`, `ơ`, `ó`, `ȯ`, `ö`).
2. Renombrando cada identificador de forma unívoca:
   - `о(a, b)` $\to a + b$
   - `օ(a, b)` $\to a \cdot b$
   - `ơ(a, b)` $\to a \oplus b$
   - `ὄ(a, b)` $\to a$
   - `ὂ(a, b)` $\to b$
   - `ȯ(a, b)` $\to a \bmod b$
   - `ὁ` es la lista de 28 enteros `[158, 163, 200, ..., 226, 241]`.
3. Al sustituir estas definiciones en la condición del bucle `for ö in range(len(ὁ) - 1):`:
   $$\text{о}(\text{ὄ}(\text{ó}, \text{ò}), \text{ὂ}(\text{ó}, \text{ò})) = \text{ord}(\text{guess}[i]) + \text{ord}(\text{guess}[i+1])$$
   Mientras que el índice de la lista `ὁ` es:
   $$\text{ơ}(i, \text{ȯ}(\text{օ}(\text{ó}, \text{ò}), \text{ó})) = i \oplus ((\text{ord}(\text{guess}[i]) \cdot \text{ord}(\text{guess}[i+1])) \bmod \text{ord}(\text{guess}[i])) = i \oplus 0 = i$$
   Esto se debe a que $(a \cdot b) \bmod a = 0$ para todo entero positivo $a$.
4. Por lo tanto, el bucle verifica simplemente que para $i = 0, \dots, 26$:
   $$\text{ord}(\text{guess}[i]) + \text{ord}(\text{guess}[i+1]) = \text{ὁ}[i]$$
5. El comentario en `ooo.py` indica que la flag comienza con `HVM{`, por lo que `guess[0] = 'H'` (`ord('H') = 72`). Conociendo `guess[0]`, cada carácter siguiente se obtiene como $\text{guess}[i+1] = \text{chr}(\text{ὁ}[i] - \text{ord}(\text{guess}[i]))$ hasta `guess[27] = 't'`. El último elemento `ὁ[27] = 241` cumple `241 - ord('t') = 241 - 116 = 125 = ord('}')`, cerrando la flag.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
target = [
    158, 163, 200, 175, 160, 216, 203, 211, 220, 155,
    146, 143, 163, 210, 147, 166, 165, 146, 195, 149,
    151, 204, 153, 165, 165, 161, 226, 241,
]

chars = [ord("H")]
for val in target:
    chars.append(val - chars[-1])

flag = "".join(map(chr, chars))
print(flag)
EOF
```

Puede comprobarse directamente con el binario original:

```bash
echo "HVM{4ll_th3_0s_4r3_d1ff3r3nt}" | python3 ooo.py
```

## Resultado

`HVM{4ll_th3_0s_4r3_d1ff3r3nt}`

## Lecciones aprendidas

- La ofuscación mediante homoglifos Unicode no oculta la estructura sintáctica del AST; basta normalizar los identificadores (o inspeccionar sus códigos Unicode con `ord()`) para leer el algoritmo real.
- Expresiones aparentemente complejas como `i ^ ((a * b) % a)` suelen ser identidades aritméticas triviales diseñadas para distraer durante el análisis estático.
