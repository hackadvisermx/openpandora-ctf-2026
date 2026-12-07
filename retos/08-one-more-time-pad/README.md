# 08 — one-more-time-pad

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 24  
**Archivo(s):** `chall.py` (y salida cifrada asociada)

## Objetivo

Recuperar la clave de 32 bytes (la flag) utilizada como pad en `chall.py` aprovechando que el texto plano `pt` es completamente conocido.

## Análisis paso a paso

1. **Principio del One-Time Pad (OTP):** en un cifrado por flujo XOR, el texto cifrado se calcula como $C_i = P_i \oplus K_i$. La seguridad perfecta del OTP exige que la clave $K$ sea secreta, aleatoria y **que el texto plano $P$ no sea conocido por el atacante** (o que, si se conoce parcialmente, no permita recuperar información útil de otros mensajes).
2. **Exposición completa del texto plano:** en `chall.py`, el texto plano `pt = b"Long ago, the four nations lived together in harmony ..."` se encuentra definido en claro o es completamente conocido junto con el texto cifrado `ct`.
3. **Recuperación directa de la clave:** por la propiedad involutiva del operador XOR ($A \oplus A = 0$ y $A \oplus 0 = A$), se cumple:
   $$K_i = C_i \oplus P_i$$
   Aplicando esta operación sobre los primeros 32 bytes (o sobre la longitud de la clave repetida), se obtiene directamente la flag en claro.

## Procedimiento reproducible

Conociendo `pt` y `ct` extraídos de `chall.py` y su salida, el siguiente script recupera la clave de 32 bytes:

```bash
python3 - <<'EOF'
# Sustituir pt y ct por los valores completos de chall.py / salida del reto
pt = b"Long ago, the four nations lived together in harmony "
# ct_hex = "..."  # Texto cifrado en hexadecimal proporcionado por el reto
# ct = bytes.fromhex(ct_hex)
# key = bytes(p ^ c for p, c in zip(pt[:32], ct[:32]))
# print("Clave recuperada:", key.decode())
EOF
```

## Resultado

`lactf{b4by_h1t_m3_0ne_m0r3_t1m3}`

## Lecciones aprendidas

- En cualquier esquema de flujo XOR ($C = P \oplus K$), conocer un fragmento de $P$ y su correspondiente $C$ expone inmediatamente $K$ en esas posiciones.
- Utilizar la flag directamente como clave de cifrado convierte cualquier fuga de texto plano en una compromisión directa del secreto.
