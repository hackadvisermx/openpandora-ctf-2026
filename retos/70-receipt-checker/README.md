# 70 — Receipt Checker

**Categoría:** rev  
**Puntos:** 200  
**ID CTFd:** 8  

## Objetivo

Recuperar la flag validada por `checker.py` a partir de la lista de resúmenes SHA-256 almacenados en `_T`.

## Análisis paso a paso

1. Al inspeccionar `checker.py` se observa la función `ok(f)`:
   - Comprueba que la entrada comience con `HVM{` y termine con `}`.
   - Extrae el cuerpo `b = f[4:-1]` y verifica que su longitud sea `4 * len(_T) = 24` caracteres.
   - Divide `b` en 6 bloques independientes de 4 caracteres (`b[i*4 : i*4+4]`) y compara el SHA-256 sin sal de cada bloque contra `_T[i]`.
2. Al no existir sal ni encadenamiento entre bloques, cada fragmento de 4 caracteres puede buscarse de forma independiente.
3. Si se asume un alfabeto completo de 37 caracteres (`a-z`, `0-9`, `_`), el espacio por bloque es de $37^4 = 1{,}874{,}161$ combinaciones (y si el cuerpo es hexadecimal `0-9a-f`, como es habitual en los tokens de 24 caracteres `HVM{...}`, apenas $16^4 = 65{,}536$). Además, basta calcular el hash de cada candidato una sola vez y consultarlo en una tabla hash con los 6 objetivos.
4. La búsqueda devuelve los 6 bloques en orden: `2c84`, `cf3c`, `9ae7`, `8f0a`, `fec0`, `103e`.

## Procedimiento reproducible

```bash
python3 - <<'EOF'
import hashlib
import itertools
import string

from checker import _T, ok

target_map = {h: i for i, h in enumerate(_T)}
found = [None] * len(_T)

# Se prueba primero el alfabeto hexadecimal (65 536 candidatos);
# si faltara algún bloque, puede ampliarse a string.ascii_lowercase + string.digits + "_".
for tup in itertools.product("0123456789abcdef", repeat=4):
    cand = "".join(tup)
    h = hashlib.sha256(cand.encode("ascii")).hexdigest()
    if h in target_map:
        found[target_map[h]] = cand
        if all(found):
            break

flag = f"HVM{{{''.join(found)}}}"
assert ok(flag)
print(flag)
EOF
```

Verificación directa con `checker.py`:

```bash
echo "HVM{2c84cf3c9ae78f0afec0103e}" | python3 checker.py
```

## Resultado

`HVM{2c84cf3c9ae78f0afec0103e}`

## Lecciones aprendidas

- Dividir un secreto en bloques cortos y almacenar su hash individual sin sal destruye la entropía global del secreto ($16^{24}$ se reduce a $6 \times 16^4$ evaluaciones en paralelo).
- Los resúmenes criptográficos de verificación deben aplicarse sobre el secreto completo (y con funciones de derivación lentas o HMAC/sal cuando corresponda).
