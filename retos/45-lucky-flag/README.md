# 45 — lucky-flag

**Categoría:** web  
**Puntos:** 100  
**ID CTFd:** 86  

## Objetivo

Recuperar la flag oculta en la aplicación web servida en `http://ctf.openpandora.tech:18084/` (archivos `index.txt`, `main.js`, `style.css`).

## Análisis paso a paso

1. **Inspección del HTML y JavaScript:**
   La página principal (`index.txt`) renderiza 10,000 elementos `.box` y carga `/main.js`. En `main.js`, el cliente selecciona un único botón aleatorio (`flagbox = boxes[Math.floor(Math.random() * boxes.length)]`) y le asigna el manejador `onclick` que revela la flag.

2. **Ofuscación en `main.js`:**
   Dentro del manejador de `flagbox`:
   - Se define una cadena literal de plantilla con escapes JSON doblemente escapados:
     ```js
     let enc = `"*4/\\u0019\\u000e\\u0017\\u0001\\t\\u001b=\\u0011\\u000eR\\u0016\\u0011=\\u0012V\\u001b=R\\u0017\\u0016\\u001f"`;
     ```
   - Al evaluarse el *template literal* de JavaScript, `\\u` se convierte en `\u` y `JSON.parse(enc)` decodifica los caracteres de control (`\u0019`, `\u000e`, etc.).
   - Posteriormente, cada carácter de `enc` se combina con XOR `0x62` (`e.charCodeAt(0) ^ 0x62`, escrito con escapes hexadecimales `\x63har\x43ode\x41t`).

3. **Decodificación directa:**
   Extrayendo `enc` de `main.js`, desescapando el *template literal* y aplicando `JSON.parse` + XOR `0x62` en Python se obtiene la flag sin necesidad de pulsar los 10,000 botones.

## Procedimiento reproducible

1. Descargar `main.js` (o inspeccionar el archivo local):

```bash
curl -s http://ctf.openpandora.tech:18084/main.js -o main.js
```

2. Ejecutar el siguiente script en Python para extraer `enc` de `main.js`, parsear los escapes JSON y aplicar XOR `0x62`:

```python
#!/usr/bin/env python3
import json
import re

with open("main.js", "r") as f:
    js = f.read()

m = re.search(r"let enc = `([^`]+)`;", js)
enc = m.group(1).replace("\\\\", "\\")
enc = json.loads(enc)

flag = "".join(chr(ord(c) ^ 0x62) for c in enc)
print(flag)
```

## Resultado

`HVM{lucky_sl0ts_p4y_0ut}`

## Lecciones aprendidas

- Toda lógica ejecutada en el navegador (selección aleatoria entre 10,000 elementos, ofuscación de métodos con `\x..` y cifrado XOR con clave fija) es completamente visible para el cliente en los recursos estáticos (`/main.js`).
- Al replicar en Python un *template literal* de JavaScript que contiene `\\uXXXX`, debe tenerse en cuenta la primera pasada de desescape de barras invertidas que realiza el motor JS antes de `JSON.parse`.
