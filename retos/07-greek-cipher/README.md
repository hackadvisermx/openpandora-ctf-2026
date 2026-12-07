# 07 — greek cipher

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 23  
**Archivo(s):** `greek.txt`

## Objetivo

Descifrar el archivo `greek.txt`, el cual contiene un texto en inglés (incluida la flag en formato `lactf{...}`) cifrado mediante una sustitución monoalfabética utilizando letras del alfabeto griego.

## Análisis paso a paso

1. **Identificación del cifrado:** el texto cifrado conserva los signos de puntuación, los espacios, las llaves `{}` y los guiones bajos `_`, mientras que las letras latinas han sido reemplazadas de forma biyectiva (uno a uno) por letras griegas. Esta preservación de estructura es característica de un **cifrado por sustitución monoalfabética**.
2. **Ataque por crib inicial:** el formato conocido de la flag (`lactf{`) aparece en el texto cifrado como `οσμιδ{`. Esto fija inmediatamente seis correspondencias exactas:
   - `ο` $\rightarrow$ `l`
   - `σ` $\rightarrow$ `a`
   - `μ` $\rightarrow$ `c`
   - `ι` $\rightarrow$ `t`
   - `δ` $\rightarrow$ `f`
3. **Análisis de frecuencias y contexto lingüístico:** al sustituir estas primeras letras en `greek.txt`, emergen fragmentos parciales en inglés y contracciones reconocibles (por ejemplo `didn't`, `well`, `must`, `congrats!`). Completando iterativamente las palabras frecuentes del inglés y validando la coherencia gramatical, se obtiene el mapeo completo de todas las letras griegas presentes.

## Procedimiento reproducible

El siguiente script en Python aplica el ataque por crib y sustitución iterativa sobre `greek.txt` (usando el crib inicial `οσμιδ{` $\rightarrow$ `lactf{` y el análisis de frecuencias de letras):

```bash
python3 - <<'EOF'
from collections import Counter

with open("greek.txt", "r", encoding="utf-8") as f:
    ct = f.read()

# Frecuencias de caracteres griegos para asistir la deducción manual/iterativa
greek_chars = [c for c in ct if "\u0370" <= c <= "\u03ff"]
print("Frecuencias (top 10):", Counter(greek_chars).most_common(10))

# Mapeo inicial derivado del crib: οσμιδ{ -> lactf{
mapping = {
    "ο": "l",
    "σ": "a",
    "μ": "c",
    "ι": "t",
    "δ": "f",
}

def apply_map(text, m):
    return "".join(m.get(c, c) for c in text)

print("\nTexto tras crib inicial:")
print(apply_map(ct, mapping))
EOF
```

Una vez completado el diccionario `mapping` con las correspondencias deducidas por contexto en inglés, se imprime el texto completo descifrado con la flag.

## Resultado

`lactf{i_guess_using_many_greek_characters_didn't_stop_you._well_played_i_must_say.congrats!}`

## Lecciones aprendidas

- Cambiar el alfabeto de salida (por ejemplo, de latín a griego) no aumenta la seguridad de una sustitución monoalfabética, ya que la distribución de frecuencias y la estructura de palabras permanecen intactas.
- Un prefijo conocido de apenas 5 o 6 caracteres (`lactf{`) proporciona un punto de anclaje suficiente para iniciar la reconstrucción del diccionario completo.
