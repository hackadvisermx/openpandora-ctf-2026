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
| 07 | greek cipher | crypto | 100 | Resuelto |
| 08 | one-more-time-pad | crypto | 100 | Resuelto |
| 09 | budget-bag | crypto | 100 | Resuelto |
| 10 | selamat pagi | crypto | 100 | Resuelto |
| 11 | bigram-times | crypto | 100 | Resuelto |
| 12 | too-loud-to-yap | crypto | 100 | Resuelto |
| 13 | lazy-bigrams | crypto | 100 | Resuelto |
| 14 | not-so-lazy-trigrams | crypto | 100 | Resuelto |
| 15 | spreading-secrets | crypto | 100 | Pendiente |
| 16 | the-clock | crypto | 100 | Resuelto |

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
- **07 — greek cipher (crypto, 100 pts)**: sustitución monoalfabética griega -> `lactf{i_guess_using_many_greek_characters_didn't_stop_you._well_played_i_must_say.congrats!}`.
- **08 — one-more-time-pad (crypto, 100 pts)**: XOR directo entre `pt` conocido y `ct` -> `lactf{b4by_h1t_m3_0ne_m0r3_t1m3}`.
- **09 — budget-bag (crypto, 100 pts)**: curva singular $y^2 = x^3 \pmod p$ reducida a mochila lineal y resuelta con LLL -> `lactf{im_w4y_t00_br0k3!}`.
- **10 — selamat pagi (crypto, 100 pts)**: sustitución monoalfabética en indonesio -> `lactf{selamat_pagi_apakah_kamu_suka_analisis_frekuensi}`.
- **11 — bigram-times (crypto, 100 pts)**: inversión de bigramas mod 67 filtrando `not_the_flag` -> `HVM{tw0_by_tw0_th3_b1gr4ms_f4ll}`.
- **12 — too-loud-to-yap (crypto, 100 pts)**: autokey Vigenère reiniciado a `AAAAA` en cada palabra en mayúsculas -> `lactf{down_with_cis_bus}`.
- **13 — lazy-bigrams (crypto, 100 pts)**: doble mapeo fonético OTAN + sustitución por bigramas resuelto con DFS -> `lactf{n0t_r34lly_4_b1gr4m_su8st1tu7ion_bu7_1_w1ll_tak3_1t_f0r_n0w}`.
- **14 — not-so-lazy-trigrams (crypto, 100 pts)**: 3 sustituciones independientes (`i % 3`) resueltas con hill-climbing -> `lactf{still_too_lazy_to_write_a_plaintext_so_heres_a_random_wikipedia_article}`.
- **16 — the-clock (crypto, 100 pts)**: grupo $x^2 + y^2 \equiv 1 \pmod p$ de orden $p+1$ suave resuelto con Pohlig-Hellman + BSGS -> `lactf{t1m3_c0m3s_f4r_u_4all}`.
