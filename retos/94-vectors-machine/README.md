# 94 — Vector's Machine

- **Categoría:** `misc`
- **Puntos:** `500`
- **ID CTFd:** `167`

## Objetivo

Recuperar los cinco pesos desconocidos $w_1, \dots, w_5$ y el sesgo $b$ de un clasificador lineal binario ($\sum_{i=1}^6 w_i x_i + b \ge 0$ con $w_6 = 1$) expuesto en `nc ctf.openpandora.tech 18165` para el equipo `736`, y decodificar la bandera oculta en sus dígitos decimales.

## Análisis paso a paso

1. **Interfaz del servicio:**
   Al conectarse, el servicio solicita el número de equipo (`736`) y luego lee seis números reales $x_1, \dots, x_6$ por línea. Responde `Cool numbers! :)` cuando $\sum_{i=1}^6 w_i x_i + b \ge 0$, o `Not cool numbers! >:(` en caso contrario, cerrando la conexión al terminar.

2. **Recuperación del sesgo $b$:**
   Evaluando en $(0, 0, 0, 0, 0, x_6)$, la desigualdad se reduce a:
   $$x_6 + b \ge 0 \iff x_6 \ge -b$$
   Aplicando búsqueda binaria sobre $x_6 \in [-10000, 0]$ (40 iteraciones) se obtiene $-b = -4146.5454$, por lo que $b = 4146.5454$.

3. **Recuperación de los pesos $w_1, \dots, w_5$:**
   Evaluando sobre los vectores canónicos $e_i + x_6 e_6$ ($x_i = 1$, resto $0$), la condición se vuelve:
   $$w_i + b + x_6 \ge 0 \iff x_6 \ge -(w_i + b)$$
   Una búsqueda binaria por cada $i \in \{1, \dots, 5\}$ encuentra el umbral $t_i = -(w_i + b)$, de donde $w_i = (-b) - t_i$:
   - $w_1 = 4841.5040$
   - $w_2 = 5154.5352$
   - $w_3 = 4246.4553$
   - $w_4 = 5052.5443$
   - $w_5 = 4246.5454$
   - $b = 4146.5454$

4. **Decodificación de la bandera:**
   Al formatear cada valor como `DDDD.DDDD` y tomar sus pares de dos dígitos sin punto decimal, se obtienen 24 enteros en `[40, 54]`:
   `[48, 41, 50, 40, 51, 54, 53, 52, 42, 46, 45, 53, 50, 52, 54, 43, 42, 46, 54, 54, 41, 46, 54, 54]`.
   Restando `40` a cada par (`0..15` en hexadecimal) resulta la cadena de 24 nibbles `81a0bedc265dace326ee16ee`.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py`:

```python
#!/usr/bin/env python3
import socket

HOST = "ctf.openpandora.tech"
PORT = 18165
TEAM_ID = 736


def query(nums):
    with socket.create_connection((HOST, PORT), timeout=10) as s:
        payload = f"{TEAM_ID}\n" + "\n".join(str(x) for x in nums) + "\n"
        s.sendall(payload.encode())
        out = b""
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            out += chunk
    if b"Cool numbers!" in out:
        return True
    if b"Not cool numbers!" in out:
        return False
    raise RuntimeError(f"Unexpected response: {out!r}")


def bs_float(prefix, lo, hi, iters=40):
    assert not query(prefix + [lo])
    assert query(prefix + [hi])
    for _ in range(iters):
        mid = (lo + hi) / 2
        if query(prefix + [mid]):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def main():
    b_neg = bs_float([0, 0, 0, 0, 0], -10000.0, 0.0, iters=40)
    b = -b_neg
    print(f"b   = {b:.4f}")

    weights = []
    for i in range(5):
        vec = [0] * 5
        vec[i] = 1
        t = bs_float(vec, -15000.0, 0.0, iters=42)
        w_i = b_neg - t
        weights.append(w_i)
        print(f"w_{i+1} = {w_i:.4f}")

    pairs = []
    for val in weights + [b]:
        s = f"{val:.4f}".replace(".", "")
        for j in range(0, 8, 2):
            pairs.append(int(s[j : j + 2]))

    hex_str = "".join(f"{p - 40:x}" for p in pairs)
    print(f"Decoded flag: HVM{{{hex_str}}}")


if __name__ == "__main__":
    main()
```

```bash
python3 solve.py
```

## Resultado

`HVM{81a0bedc265dace326ee16ee}`

## Lecciones aprendidas

- Un oráculo binario sobre un semiespacio lineal $\langle w, x \rangle + b \ge 0$ revela todos sus parámetros mediante búsqueda binaria sobre $b$ y sobre los vectores de la base canónica.
- Mantener una escala fija en las consultas y verificar linealidad en un punto adicional ($100 e_1$) evita errores de redondeo en frontera.
