# 12 — too-loud-to-yap

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 29  
**Archivo(s):** `ct.txt`

## Objetivo

Descifrar `ct.txt`, generado mediante una variante del cifrado Vigenère *autokey* cuya clave se reinicia cada vez que aparece una palabra escrita completamente en mayúsculas.

## Análisis paso a paso

1. **Inspección de `ct.txt`:** el texto alterna prosa normal (con mayúscula inicial, minúsculas, signos de puntuación y la flag `lactf{ooyg_blhd_pea_ubu}`) con palabras en mayúsculas aisladas: `LACTF`, `HERES`, `THING`, `THERE`, `MOVIEA`, `STOPS`, `THCISA`, `OUTED`, `WHATS`, `QUITE`, `ATTHE`.
2. **Observación de los primeros caracteres tras cada palabra en mayúsculas:** inmediatamente después de cada palabra en mayúsculas, las siguientes letras del texto ya son legibles sin desplazamiento:
   - Tras `LACTF`: `Here’s` (5 letras sin cifrar)
   - Tras `HERES`: `a thin` (5 letras `athin` sin cifrar, luego `g` empieza a desplazarse)
   - Tras `THING`: `that h...` (`thath` sin cifrar)
   - Tras `OUTED`: `lactf{...}` (`lactf` sin cifrar, seguido de `ooyg_blhd_pea_ubu`)
3. **Deducción del mecanismo *autokey*:**
   - La clave tiene longitud **5**.
   - Cada palabra en mayúsculas ($\ge 2$ letras) reinicia la clave a `AAAAA` (vector `[0, 0, 0, 0, 0]`), por lo que las 5 letras alfabéticas siguientes se cifran con desplazamiento `0`.
   - A partir de la sexta letra, cada letra descifrada $p_i$ pasa a alimentar la cola de la clave *autokey* (FIFO de longitud 5), cifrando/descifrando según $p_i = (c_i - k_i) \bmod 26$.
4. **Descifrado de la flag:** aplicando esta regla secuencialmente sobre todo `ct.txt`, la cadena `lactf{ooyg_blhd_pea_ubu}` se descifra exactamente a `lactf{down_with_cis_bus}` en coherencia con el contexto de la historia (*"Down with Cis"*).

## Procedimiento reproducible

Ejecutar el siguiente script en Python sobre `ct.txt`:

```bash
python3 - <<'EOF'
import re

with open("ct.txt", "r", encoding="utf-8") as f:
    ct = f.read()

tokens = re.findall(r"[A-Za-z]+|[^A-Za-z]+", ct)
key = [0, 0, 0, 0, 0]
out = []

for tok in tokens:
    if tok.isalpha() and tok.isupper() and len(tok) >= 2:
        key = [0, 0, 0, 0, 0]
        out.append(tok)
    elif tok.isalpha():
        dec = []
        for ch in tok:
            k = key.pop(0)
            base = ord("A") if ch.isupper() else ord("a")
            p = (ord(ch) - base - k) % 26
            dec.append(chr(base + p))
            key.append(p)
        out.append("".join(dec))
    else:
        out.append(tok)

print("".join(out))
EOF
```

## Resultado

`lactf{down_with_cis_bus}`

## Lecciones aprendidas

- En un cifrado *autokey* con reinicios periódicos a una clave fija (como `AAAAA`), los primeros $L$ caracteres posteriores a cada reinicio aparecen en texto plano, revelando tanto la longitud de la clave ($L = 5$) como el mecanismo de retroalimentación del texto plano.
- Una vez conocida la longitud de clave y el evento de reinicio, el descifrado es completamente determinista sin necesidad de conocer ninguna clave secreta adicional.
