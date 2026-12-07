# 13 — lazy-bigrams

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 30  
**Archivo(s):** `chall.py`, `ct.txt`

## Objetivo

Descifrar `ct.txt` (2158 caracteres), generado al codificar dos veces la flag con el alfabeto fonético de la OTAN (`phonetic_mapping`) y aplicar después una sustitución biyectiva aleatoria sobre bigramas (`sub_bigrams`).

## Análisis paso a paso

1. **Análisis de `chall.py`:**
   - La función `phonetic_mapping(ptext)` elimina caracteres fuera de `[a-zA-Z0-9_{}]`, convierte a mayúsculas, reemplaza cada carácter por su palabra OTAN (`A` $\rightarrow$ `ALPHA`, `_` $\rightarrow$ `UNDERSCORE`, `{` $\rightarrow$ `OPENCURLYBRACE`, `}` $\rightarrow$ `CLOSECURLYBRACE`, `0` $\rightarrow$ `ZERO`, etc.) y añade una `X` al final si la longitud es impar.
   - Se aplica `pt = phonetic_mapping(phonetic_mapping(flag))`.
   - Luego, `encryption(pt)` divide `pt` en bigramas de 2 letras y aplica una permutación aleatoria fija `sub_bigrams` de los $26^2 = 676$ bigramas posibles.
2. **Restricción estructural extrema:**
   - Aunque hay 676 bigramas, el texto plano `pt` no es texto arbitrario: cada carácter de la flag se expande determinísticamente a una secuencia fija de entre 20 y 70 letras (por ejemplo, `L` $\rightarrow$ `LIMA` $\rightarrow$ `LIMAINDIAMIKALFA`... es decir, `LIMAINDAMIKEALPHA`).
   - Además, el prefijo conocido `LACTF{` fija de inmediato los primeros **215 caracteres** (107 bigramas completos) de `pt`, estableciendo más de cien pares de la biyección `ct_bigram <-> pt_bigram`.
3. **Búsqueda por *backtracking* (DFS):**
   - Al probar carácter por carácter del alfabeto permitido de la flag (`A-Z0-9_}`), cada candidato añade decenas de bigramas consecutivos a `pt`.
   - Cualquier carácter incorrecto produce de inmediato una contradicción en la biyección (`c2p` o `p2c`), podando la rama casi al instante y conduciendo de forma única a la flag completa.

## Procedimiento reproducible

Ejecutar el siguiente solver DFS en Python en el mismo directorio que `ct.txt`:

```bash
python3 - <<'EOF'
with open("ct.txt", "r", encoding="utf-8") as f:
    ct = f.read().strip()

phonetic_map = {
    "A": "ALPHA", "B": "BRAVO", "C": "CHARLIE", "D": "DELTA", "E": "ECHO",
    "F": "FOXTROT", "G": "GOLF", "H": "HOTEL", "I": "INDIA", "J": "JULIETT",
    "K": "KILO", "L": "LIMA", "M": "MIKE", "N": "NOVEMBER", "O": "OSCAR",
    "P": "PAPA", "Q": "QUEBEC", "R": "ROMEO", "S": "SIERRA", "T": "TANGO",
    "U": "UNIFORM", "V": "VICTOR", "W": "WHISKEY", "X": "XRAY", "Y": "YANKEE",
    "Z": "ZULU", "_": "UNDERSCORE", "{": "OPENCURLYBRACE", "}": "CLOSECURLYBRACE",
    "0": "ZERO", "1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR",
    "5": "FIVE", "6": "SIX", "7": "SEVEN", "8": "EIGHT", "9": "NINE",
}

double_nato = {
    ch: "".join(phonetic_map[c] for c in word)
    for ch, word in phonetic_map.items()
}

ct_bigrams = [ct[i:i + 2] for i in range(0, len(ct), 2)]
alphabet = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_}")

def check_and_extend(start_bi, pt_str, c2p, p2c):
    end_bi = len(pt_str) // 2
    if end_bi > len(ct_bigrams):
        return None
    new_c2p = dict(c2p)
    new_p2c = dict(p2c)
    for bi in range(start_bi, end_bi):
        pb = pt_str[bi * 2:bi * 2 + 2]
        cb = ct_bigrams[bi]
        if (cb in new_c2p and new_c2p[cb] != pb) or (pb in new_p2c and new_p2c[pb] != cb):
            return None
        new_c2p[cb] = pb
        new_p2c[pb] = cb
    return new_c2p, new_p2c

def solve(flag_chars, pt_str, c2p, p2c):
    if flag_chars.endswith("}"):
        for candidate in (pt_str, pt_str + double_nato["X"]):
            for padded in (candidate, candidate + "X"):
                if len(padded) == len(ct) and check_and_extend(len(pt_str) // 2, padded, c2p, p2c):
                    return flag_chars
        return None

    start_bi = len(pt_str) // 2
    for ch in alphabet:
        nxt_pt = pt_str + double_nato[ch]
        res = check_and_extend(start_bi, nxt_pt, c2p, p2c)
        if res is not None:
            sol = solve(flag_chars + ch, nxt_pt, res[0], res[1])
            if sol is not None:
                return sol
    return None

prefix_pt = "".join(double_nato[c] for c in "LACTF{")
c2p0, p2c0 = check_and_extend(0, prefix_pt, {}, {})
flag = solve("LACTF{", prefix_pt, c2p0, p2c0)
print("Flag:", flag.lower())
EOF
```

## Resultado

`lactf{n0t_r34lly_4_b1gr4m_su8st1tu7ion_bu7_1_w1ll_tak3_1t_f0r_n0w}`

## Lecciones aprendidas

- Codificar un mensaje con un alfabeto redundante (como el fonético OTAN aplicado dos veces) antes de una sustitución por bloques no añade seguridad: al contrario, introduce una redundancia masiva que permite podar cualquier hipótesis errónea mediante *backtracking*.
- Cualquier esquema determinista basado en sustitución por bigramas colapsa cuando el texto plano tiene una gramática estricta y un prefijo conocido (`lactf{`).
