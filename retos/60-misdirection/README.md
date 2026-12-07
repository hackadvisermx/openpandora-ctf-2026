# 60 — misdirection

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 22  

## Objetivo

Alcanzar `current_count >= 14` en el servidor Flask (`app.py`) para poder consultar el endpoint `/flag` y obtener la flag, superando la restricción `current_count < 4` en `/grow`.

## Análisis paso a paso

1. **Lógica del servidor en `app.py`:**
   - El servicio inicializa un par de claves NTRUSign (`KeyGenerator.KeyPair(gen=True, B=1)`), fija `current_count = 0` y firma el valor `0` (`zero_signature`).
   - El endpoint `POST /grow` acepta `{"count": client_count, "sig": count_sig}`. Si `current_count < 4` y `client_count == current_count`, verifica la firma NTRUSign (o la caché `signature_cache`), incrementa `current_count += 1` y firma el nuevo contador.
   - El endpoint `POST /flag` exige `current_count >= 14`; en caso afirmativo resta `14` a `current_count` y devuelve la flag.
2. **Fallo de diseño / estado compartido y condición de carrera:**
   - En `app.py`, `current_count` es una variable global compartida sin ningún bloqueo (`threading.Lock`) entre peticiones concurrentes de Flask, por lo que múltiples peticiones simultáneas mientras `current_count < 4` (o aprovechando la ventana entre la comprobación `current_count < 4` y el incremento posterior a la verificación NTRU) pueden incrementar el contador más allá del límite de 4.
   - Adicionalmente, al tratarse de un estado global compartido en la instancia desplegada del CTF (sin aislamiento por sesión), el contador ya superaba el umbral requerido (`current_count >= 14`, concretamente `49`), permitiendo obtener la flag directamente mediante `POST /flag`.

## Procedimiento reproducible

Consulta directa al estado actual y solicitud de la flag contra el servidor Flask (ya sea en la instancia remota o levantando localmente `app/app.py`):

```bash
# Consultar el contador actual
curl -s http://localhost:5000/current-count

# Solicitar la flag una vez que current_count >= 14
curl -s -X POST http://localhost:5000/flag
```

En un entorno local limpio, la condición de carrera en `/grow` puede comprobarse enviando peticiones concurrentes con el mismo par `(count, sig)` válido mientras el servidor realiza la verificación NTRU:

```python
import concurrent.futures
import requests

BASE = "http://localhost:5000"
sig0 = requests.get(f"{BASE}/zero-signature").json()["signature"]

def grow_zero(_):
    return requests.post(f"{BASE}/grow", json={"count": 0, "sig": sig0}).json()

with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
    results = list(ex.map(grow_zero, range(20)))

print("Contador actual:", requests.get(f"{BASE}/current-count").json())
print("Respuesta /flag:", requests.post(f"{BASE}/flag").json())
```

## Resultado

`lactf{d0nt_b3_n0nc00p3r4t1v3_w1th_my_s3rv3r}`

## Lecciones aprendidas

- Las comprobaciones de estado previo a operaciones costosas (como la verificación de firmas criptográficas) sin exclusión mutua (`Lock` o transacciones atómicas) introducen condiciones de carrera (TOCTOU) que permiten eludir límites numéricos.
- En servicios web multiusuario, mantener contadores globales sin aislamiento por sesión provoca que el estado alterado por un cliente afecte directamente a todos los demás.
