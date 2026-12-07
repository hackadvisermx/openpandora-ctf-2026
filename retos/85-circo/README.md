# 85 — Circo

- **Categoría:** `rev`
- **Puntos:** `300`
- **ID CTFd:** `125`

## Objetivo

Inspeccionar el servicio web en `http://ctf.openpandora.tech:18119/`, analizar la lógica cliente de sus recursos estáticos y descubrir cómo responde el *endpoint* del simulador de circuitos para recuperar la bandera.

## Análisis paso a paso

1. **Enumeración de la página principal (`/`):**
   Al consultar `http://ctf.openpandora.tech:18119/`, el servidor entrega `index.html` (*"Circo-SDK | Your Unfair Advantage in Circuit Simulation"*), que enlaza hacia `demo.html`.

2. **Inspección de `demo.html`:**
   Al revisar el código fuente de `demo.html`, se observan dos archivos de ejemplo (`signed_gol.prg` y `signed_counter.prg`) y una función JavaScript `handleGeneration()` que realiza una petición a `/circo.circo` incluyendo la cabecera HTTP `Range: bytes=0-<want>`.

3. **Consulta a `/circo.circo` con cabecera `Range`:**
   - Una petición sin cabecera `Range` devuelve `HTTP/1.1 500` con el mensaje `Missing Range header.`.
   - Al incluir `Range: bytes=0-100` (tanto en `GET` como en `POST`), el servidor responde `HTTP/1.1 206` (`Content-Range: bytes 0-100/*`) devolviendo directamente la bandera de 22 bytes.

## Procedimiento reproducible

1. Usando `curl`:

```bash
curl -s -H "Range: bytes=0-100" http://ctf.openpandora.tech:18119/circo.circo
```

2. O mediante Python (`solve.py`):

```python
#!/usr/bin/env python3
import urllib.request

URL = "http://ctf.openpandora.tech:18119/circo.circo"

req = urllib.request.Request(
    URL,
    headers={"Range": "bytes=0-100"},
    method="GET",
)
with urllib.request.urlopen(req) as resp:
    print(resp.read().decode("utf-8"))
```

## Resultado

`HVM{w5_circo_5f8e392b}`

## Lecciones aprendidas

- Revisar el JavaScript del *frontend* (`demo.html`) revela los *endpoints* internos y las cabeceras HTTP requeridas por la API (en este caso `Range: bytes=...`).
- Los mensajes de error explícitos del servidor (`Missing Range header.`) confirman inmediatamente el contrato esperado por el *endpoint*.
