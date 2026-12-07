# 24 — patricks-paraflag

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 47  

## Objetivo

Analizar el binario ELF `patricks-paraflag` e invertir la transformación aplicada sobre la entrada del usuario para recuperar la flag esperada.

## Análisis paso a paso

1. **Identificación del binario y cadenas embebidas:**
   Al ejecutar `file patricks-paraflag`, se confirma que es un ejecutable ELF de 64 bits (`x86-64`, PIE, *not stripped*, compilado desde `patricks-paraflag.c`). Al listar sus cadenas con `strings`, destacan:
   - `"What do you think the flag is? "`
   - `"l_alcotsft{_tihne__ifnlfaign_igtoyt}"` (36 caracteres)
   - `"You got the flag wrong >:("`
   - `"That's the flag! :D"`

2. **Análisis de la transformación en `main`:**
   El programa lee la entrada del usuario, verifica que tenga la longitud esperada (`36` caracteres) y construye un búfer de salida intercalando la primera mitad (`in[0..17]`) con la segunda mitad (`in[18..35]`):
   $$\text{out}[2i] = \text{in}[i], \qquad \text{out}[2i + 1] = \text{in}\left[\frac{N}{2} + i\right] \quad \left(0 \le i < \frac{N}{2}\right)$$
   Finalmente compara `out` con la cadena objetivo `target = "l_alcotsft{_tihne__ifnlfaign_igtoyt}"`.

3. **Inversión de la permutación:**
   Dado que los caracteres de la primera mitad ocupan exactamente los índices pares (`target[::2]`) y los de la segunda mitad ocupan los índices impares (`target[1::2]`), la transformación se invierte de manera inmediata concatenando ambas subsecuencias:
   $$\text{flag} = \text{target}[::2] + \text{target}[1::2]$$

## Procedimiento reproducible

Inspección de cadenas del binario:

```bash
file patricks-paraflag
strings patricks-paraflag | grep -E "l_alc|flag"
```

Script en Python (`solve.py`) para invertir la transformación (o extraer automáticamente la cadena objetivo del binario):

```python
target = "l_alcotsft{_tihne__ifnlfaign_igtoyt}"
flag = target[::2] + target[1::2]
print("Longitud:", len(target))
print("Flag:", flag)
```

Ejecución:

```bash
python3 solve.py
```

## Resultado

`lactf{the_flag_got_lost_in_infinity}`

## Lecciones aprendidas

- Las permutaciones por intercalado de mitades (*perfect shuffle* / *riffle*) son invertibles en tiempo lineal separando índices pares e impares (`s[::2] + s[1::2]`).
- En binarios *not stripped*, combinar `strings` con el desensamblado de `main` permite identificar rápidamente las constantes de comparación y la lógica de transformación.
