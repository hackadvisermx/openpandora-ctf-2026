# 57 — valentines-day

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 19  

## Objetivo

Descifrar `ct.txt` aprovechando el texto en claro conocido de `intro.txt` (cifrado Vigenère con clave de 161 caracteres).

## Análisis paso a paso

1. **Ataque de texto en claro conocido (Known-Plaintext Attack):** En un cifrado Vigenère, únicamente los caracteres alfabéticos consumen y rotan según la clave, mientras que espacios, signos de puntuación y dígitos se conservan intactos. Para cada par de letras $(p_i, c_i)$, el desplazamiento de la clave es:
   $$k_i = (c_i - p_i) \bmod 26$$
2. **Recuperación del prefijo de la clave:** `intro.txt` contiene las primeras líneas en claro correspondientes al inicio de `ct.txt` (`On this Valentine's day...` $\leftrightarrow$ `Br olzy Jnyetbdrc'g xun...`). Extrayendo las 106 letras de `intro.txt` y alineándolas con las 106 primeras letras de `ct.txt`, se recuperan los primeros 106 caracteres de la clave: `nevergonnagiveyouupnevergonnaletyoudownn...`.
3. **Descifrado de la línea de la flag:** La longitud total de la clave es 161 caracteres (detectable también por examen de Kasiski / índice de coincidencia, o por la periodicidad de la frase repetida). La línea 12 de `ct.txt` (`NJZ{e0s3y_4z3_m3h_a1db3lh_4e3_x00}`) comienza en un índice de letra que cae en las posiciones `5..20` módulo `161`, donde la clave es `gonnagiveyouupne` —un fragmento ya recuperado en el prefijo de 106 letras—, revelando la flag completa sin necesidad de reconstruir los 55 caracteres restantes de la clave.

## Procedimiento reproducible

```python
with open("intro.txt", "r", encoding="utf-8") as f:
    intro = f.read()
with open("ct.txt", "r", encoding="utf-8") as f:
    ct = f.read()

p_letters = [c.lower() for c in intro if c.isalpha()]
c_letters = [c.lower() for c in ct if c.isalpha()][: len(p_letters)]

key_prefix = [
    chr((ord(c) - ord(p)) % 26 + ord("a"))
    for p, c in zip(p_letters, c_letters)
]
print("Prefijo de clave (40 chars):", "".join(key_prefix[:40]))

KEY_LEN = 161
key = key_prefix + [None] * (KEY_LEN - len(key_prefix))

plaintext = []
idx = 0
for ch in ct:
    if ch.isalpha():
        k = key[idx % KEY_LEN]
        if k is None:
            plaintext.append("_")
        else:
            base = ord("A") if ch.isupper() else ord("a")
            plaintext.append(chr((ord(ch) - base - (ord(k) - ord("a"))) % 26 + base))
        idx += 1
    else:
        plaintext.append(ch)

for line in "".join(plaintext).splitlines():
    if "HVM{" in line:
        print("Flag:", line)
```

## Resultado

`HVM{r0s3s_4r3_r3d_c1ph3rs_4r3_t00}`

## Lecciones aprendidas

- En un cifrado polialfabético como Vigenère, conocer un fragmento suficientemente largo del texto en claro expone directamente los desplazamientos de la clave y permite descifrar cualquier bloque que caiga en esos mismos índices módulo la longitud de la clave.
- Mantener sin cifrar la puntuación y los dígitos del formato de la flag (`{`, `_`, `0`, `4`, `3`) facilita además la validación inmediata del alineamiento.
