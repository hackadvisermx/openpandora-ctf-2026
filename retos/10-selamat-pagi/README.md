# 10 — selamat pagi

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 27  
**Archivo(s):** `message.txt`

## Objetivo

Descifrar `message.txt`, un mensaje escrito en indonesio que incluye la flag y fue cifrado mediante sustitución monoalfabética sobre el alfabeto latino.

## Análisis paso a paso

1. **Identificación del cifrado:** `message.txt` conserva mayúsculas/minúsculas, espacios, signos de puntuación y el formato `{...}` de la flag, lo que indica una **sustitución monoalfabética**.
2. **Ataque por crib inicial:** el bloque de la flag comienza con `bkvim{`, que corresponde al prefijo conocido `lactf{`:
   - `b` $\rightarrow$ `l`
   - `k` $\rightarrow$ `a`
   - `v` $\rightarrow$ `c`
   - `i` $\rightarrow$ `t`
   - `m` $\rightarrow$ `f`
3. **Uso del idioma objetivo (indonesio):** tras aplicar el crib inicial, el texto circundante revela estructuras típicas del indonesio (*"Ini adalah pesan yang aman dengan sempurna..."*). Palabras de alta frecuencia como `ini`, `adalah`, `yang`, `dengan` y el saludo `selamat pagi` permiten completar de forma iterativa la tabla de sustitución completa hasta recuperar la flag íntegra.

## Procedimiento reproducible

El siguiente script en Python realiza el conteo de frecuencias y aplica el diccionario de sustitución sobre `message.txt`:

```bash
python3 - <<'EOF'
from collections import Counter

with open("message.txt", "r", encoding="utf-8") as f:
    ct = f.read()

letters = [c.lower() for c in ct if c.isalpha()]
print("Frecuencias (top 10):", Counter(letters).most_common(10))

# Mapeo inicial a partir del crib: bkvim{ -> lactf{
mapping = {
    "b": "l",
    "k": "a",
    "v": "c",
    "i": "t",
    "m": "f",
}

def decrypt(text, m):
    out = []
    for c in text:
        low = c.lower()
        if low in m:
            rep = m[low]
            out.append(rep.upper() if c.isupper() else rep)
        else:
            out.append(c)
    return "".join(out)

print("\nTexto tras crib inicial:")
print(decrypt(ct, mapping))
EOF
```

Completando `mapping` con las deducciones de vocabulario indonesio se obtiene el texto en claro completo junto con la flag.

## Resultado

`lactf{selamat_pagi_apakah_kamu_suka_analisis_frekuensi}`

## Lecciones aprendidas

- El análisis de frecuencias y de patrones de palabras funciona independientemente del idioma del texto plano (en este caso indonesio), siempre que se identifique la lengua objetivo para reconocer palabras funcionales cortas.
- Los formatos de flag predecibles (`lactf{...}`) rompen de inmediato al menos cinco sustituciones desde el primer paso.
