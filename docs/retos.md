# Inventario de retos

Este inventario se actualizará conforme se inspeccionen y resuelvan los retos en [OpenPandora CTF](https://ctf.openpandora.tech/challenges).

| # | Título | Categoría | Puntos | Estado local |
|---:|---|---|---:|---|
| 01 | Blind Paste | misc | 50 | Resuelto |

## Registro de trabajo

### 2026-12-06

- Se inicializó el repositorio privado `hackadvisermx/openpandora-ctf-2026`.
- Se abrió el navegador de prueba en `https://ctf.openpandora.tech/challenges` para iniciar sesión.
- Se inventariaron 151 retos en 6 categorías (`misc`: 30, `crypto`: 30, `forensics`: 9, `rev`: 30, `web`: 18, `pwn`: 34).
- **01 — Blind Paste (misc, 50 pts)**: se descargó `blind-paste.zip`, se decodificó `token.txt` (Base64 -> Base32 -> Hex) y se envió `HVM{b14ba1a625509ed186197ab2}` con respuesta `Correct`.
