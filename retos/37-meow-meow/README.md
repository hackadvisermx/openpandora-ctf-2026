# 37 — meow meow

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 67  

## Objetivo

Encontrar la entrada de 35 caracteres aceptada por el autómata de estados definido en el binario `meow` y los archivos `data1`..`data7` dentro de `data.zip`.

## Análisis paso a paso

1. **Estructura del binario `meow`:**
   `meow` lee una cadena de 35 caracteres y verifica que cada carácter pertenezca al alfabeto de 29 símbolos `"abcdefghijklmnopqrstuvwxyz_{}"` (índices `0..28`).

2. **Partición en 7 bloques independientes:**
   La entrada se divide en 7 bloques contiguos de 5 caracteres. Para cada bloque $i \in \{1, \dots, 7\}$, el binario abre el archivo `data{i}` (84,986,356 bytes cada uno, equivalente a $732{,}641$ nodos de $29 \times 4 = 116$ bytes = `0x74` bytes).

3. **Transiciones del autómata:**
   Cada nodo $u$ es un arreglo de 29 enteros `int32_t` little-endian, donde `tabla[u][c]` indica el siguiente estado al leer el carácter de índice `c`. Partiendo del estado `0`, tras 5 transiciones el estado final debe ser exactamente `0x63617400` (`"cat\0"` en big-endian).

4. **Búsqueda inversa:**
   En lugar de explorar $29^5 \approx 2.05 \times 10^7$ caminos hacia adelante por archivo, resulta mucho más directo invertir el grafo de transiciones y retroceder 5 pasos desde el estado objetivo `0x63617400` hasta el estado `0`. Cada `data{i}` produce exactamente un bloque válido de 5 caracteres.

## Procedimiento reproducible

1. Verificar el contenido de `data.zip`:

```bash
unzip -l data.zip
```

2. Ejecutar el siguiente script en Python para leer `data1`..`data7` directamente desde `data.zip` y reconstruir los 7 bloques mediante búsqueda hacia atrás:

```python
#!/usr/bin/env python3
import struct
import zipfile

ALPHA = "abcdefghijklmnopqrstuvwxyz_{}"
TARGET = 0x63617400

with zipfile.ZipFile("data.zip") as zf:
    blocks = []
    for i in range(1, 8):
        raw = zf.read(f"data{i}")
        n_nodes = len(raw) // (29 * 4)

        rev = {}
        for u in range(n_nodes):
            row = struct.unpack_from("<29i", raw, u * 29 * 4)
            for ch_idx, v in enumerate(row):
                rev.setdefault(v, []).append((u, ch_idx))

        paths = [(TARGET, "")]
        for _ in range(5):
            nxt = []
            for state, suffix in paths:
                for u, ch_idx in rev.get(state, []):
                    nxt.append((u, ALPHA[ch_idx] + suffix))
            paths = nxt

        sols = [s for st, s in paths if st == 0]
        print(f"data{i}: {sols[0]}")
        blocks.append(sols[0])

print("Flag:", "".join(blocks))
```

## Resultado

`lactf{meow_you_found_me_epcsihnxos}`

## Lecciones aprendidas

- Dividir una contraseña en bloques independientes reduce exponencialmente la complejidad de verificación, pero también permite atacar cada bloque por separado.
- En autómatas deterministas grandes con un único estado de aceptación (`0x63617400`), la búsqueda hacia atrás (*backward search*) suele tener un factor de ramificación mucho menor que la búsqueda hacia adelante desde el estado inicial.
