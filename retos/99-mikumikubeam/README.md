# 99 — mikumikubeam

- **Categoría:** `misc`
- **Puntos:** `150`
- **ID CTFd:** `35`

## Objetivo

Recuperar la imagen de marca de agua oculta dentro de `mikumikusteg.png` analizando el script generador `create.sh` sin conocer el tamaño ni el *offset* aleatorios utilizados al incrustarla.

## Análisis paso a paso

1. **Inspección de `create.sh`:**
   El script genera un GIF blanco y negro con la bandera (`label:"$flag"`) y lo incrusta en `mikumikubeam.png` (842×331) mediante:
   `magick composite build/message.gif mikumikubeam.png -stegano $offset build/mikumikusteg.png`

2. **Funcionamiento de `SteganoCompositeOp` en ImageMagick:**
   ImageMagick escribe los 16 planos de bits de la imagen en escala de grises (del MSB bit 15 al LSB bit 0), tomando $N = W \times H$ bits por plano a partir del píxel lineal `offset`, modificando únicamente el bit menos significativo del canal `i % 3` en el píxel `i` de la imagen portadora.

3. **Detección automática de `offset`, $N$ y dimensiones $(W, H)$:**
   - Extrayendo la secuencia `bits[i] = px[3*i + (i % 3)] & 1` aparecen grupos de ceros (píxeles oscuros del texto sobre fondo blanco `1`) que se repiten periódicamente cada $N = 22080$ píxeles.
   - Entre los divisores de `22080`, maximizar la alineación vertical de ceros (`seg[i] == 0 and seg[i + w] == 0`) identifica unívocamente $W = 192$, $H = 115$.
   - El margen superior blanco inicia en `offset = 243` (verificable también con `magick -size 192x115+243 stegano:mikumikusteg.png decoded.png`).

4. **Reconstrucción:**
   Combinando los 8 planos más significativos se reconstruye la imagen en escala de grises de `192x115` con el texto `Congrats!` y la bandera.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py`:

```python
#!/usr/bin/env python3
import struct
import subprocess
from pathlib import Path

STEGO_PNG = Path("mikumikusteg.png")
OUT_PNG = Path("/tmp/mikumikusteg_decoded.png")


def read_rgb16(path: Path) -> tuple[int, ...]:
    raw = subprocess.check_output(["magick", str(path), "-depth", "16", "rgb:-"])
    return struct.unpack(f"<{len(raw) // 2}H", raw)


def find_bitplane_size(bits: list[int], start: int) -> int:
    zeros = [i for i in range(start, len(bits)) if bits[i] == 0]
    clusters, cur = [], [zeros[0]]
    for z in zeros[1:]:
        if z - cur[-1] > 2000:
            clusters.append((cur[0], cur[-1]))
            cur = [z]
        else:
            cur.append(z)
    clusters.append((cur[0], cur[-1]))
    deltas = sorted(clusters[k + 1][0] - clusters[k][0] for k in range(len(clusters) - 1))
    return deltas[len(deltas) // 2]


def find_dimensions(bits: list[int], n_pixels: int, start: int) -> tuple[int, int]:
    first_zero = bits.index(0, start)
    seg = bits[max(start, first_zero - 500) : min(len(bits), first_zero + 5500)]
    best = (0, 0, 0)
    for w in range(20, min(1000, n_pixels)):
        if n_pixels % w == 0:
            matches = sum(1 for i in range(len(seg) - w) if seg[i] == 0 and seg[i + w] == 0)
            if matches > best[0]:
                best = (matches, w, n_pixels // w)
    return best[1], best[2]


def main() -> None:
    px = read_rgb16(STEGO_PNG)
    n_cover = len(px) // 3
    bits = [px[3 * i + (i % 3)] & 1 for i in range(n_cover)]

    first_zero_cluster = bits.index(0, 500)
    last_pre_zero = first_zero_cluster - 1
    while last_pre_zero >= 0 and bits[last_pre_zero] == 1:
        last_pre_zero -= 1
    offset = last_pre_zero + 1

    n_wm = find_bitplane_size(bits, offset)
    w, h = find_dimensions(bits, n_wm, offset)

    gray = bytearray(n_wm)
    for b in range(8):
        start = offset + b * n_wm
        shift = 7 - b
        for i in range(n_wm):
            if start + i < len(bits):
                gray[i] |= bits[start + i] << shift

    subprocess.run(["magick", "-size", f"{w}x{h}", "-depth", "8", "gray:-", str(OUT_PNG)], input=bytes(gray), check=True)
    rows = [gray[r * w : (r + 1) * w] for r in range(h)]
    active_cols = [c for r in rows for c in range(w) if r[c] < 245]
    c0, c1 = max(0, min(active_cols) - 2), min(w, max(active_cols) + 3)
    for r in rows:
        if min(r) < 245:
            print("".join("█" if v < 128 else ("▓" if v < 200 else ("░" if v < 245 else " ")) for v in r[c0:c1]))


if __name__ == "__main__":
    main()
```

```bash
python3 solve.py
```

## Resultado

`lactf{m1ku_m1ku_n1_s7eguwu}`

## Lecciones aprendidas

- El modo `-stegano` de ImageMagick almacena la imagen plano por plano de forma periódica; incluso con `offset` y dimensiones desconocidas, la autocorrelación del flujo LSB revela ambos parámetros.
- Un texto blanco y negro produce múltiples planos de bits idénticos en la parte alta, facilitando distinguir la señal del ruido.
