# Inventario de retos

Este inventario se actualizará conforme se inspeccionen y resuelvan los retos en [OpenPandora CTF](https://ctf.openpandora.tech/challenges).

| # | Título | Categoría | Puntos | Estado local |
|---:|---|---|---:|---|
| 01 | Blind Paste | misc | 50 | Resuelto |
| 02 | Hash Mismatch | crypto | 100 | Resuelto |
| 03 | The ER Card | forensics | 100 | Resuelto |
| 04 | Lily Can't Help | misc | 100 | Resuelto |
| 05 | Audited Blend | misc | 100 | Resuelto |
| 06 | queue-incident | misc | 100 | Resuelto |

## Registro de trabajo

### 2026-12-06

- Se inicializó el repositorio privado `hackadvisermx/openpandora-ctf-2026`.
- Se abrió el navegador de prueba en `https://ctf.openpandora.tech/challenges` para iniciar sesión.
- Se inventariaron 151 retos en 6 categorías (`misc`: 30, `crypto`: 30, `forensics`: 9, `rev`: 30, `web`: 18, `pwn`: 34).
- **01 — Blind Paste (misc, 50 pts)**: se descargó `blind-paste.zip`, se decodificó `token.txt` (Base64 -> Base32 -> Hex) y se envió `HVM{b14ba1a625509ed186197ab2}` con respuesta `Correct`.
- **02 — Hash Mismatch (crypto, 100 pts)**: XOR con clave repetida de 8 bytes recuperada vía crib `# RECEIPT -- ` -> `HVM{5a0218e7c0fad2366b706e39}`.
- **03 — The ER Card (forensics, 100 pts)**: LSB del canal rojo en la fila 0 de `frame_060v3.png` -> `HVM{92b15cbe6d8f4185368e9100}`.
- **04 — Lily Can't Help (misc, 100 pts)**: milisegundos ASCII de las 29 respuestas `"I can't help with that request."` de `lily` -> `HVM{da4b475812921394ab9d23f3}`.
- **05 — Audited Blend (misc, 100 pts)**: 29 filas con 7 decimales en `submission.csv`, últimos 3 dígitos en orden de `id` -> `HVM{fed5e0fcb25b83dc54c6dda2}`.
- **06 — queue-incident (misc, 100 pts)**: último `ACK` en la cola `dispatch` antes del primer `DISPUTE` -> `HVM{lch_dispatch_869732}`.
