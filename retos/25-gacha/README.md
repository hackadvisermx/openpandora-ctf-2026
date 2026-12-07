# 25 — gacha

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 48  

## Objetivo

Recuperar la flag dibujada sobre `uwu.png` dentro de `chall.zip`, aprovechando la reutilización de clave en el cifrado de imágenes de ImageMagick.

## Análisis paso a paso

1. **Inspección de `package.sh` y `chall.zip`:**
   El archivo `package.sh` muestra exactamente cómo se generaron los artefactos de `chall/`:
   - Se genera una clave aleatoria de 128 bytes en `secret.key`.
   - Se dibuja el contenido de `flag.txt` en color rojo (`-fill red -pointsize 96 -draw "text 50,540 ..."`) sobre `img/uwu.png` para producir `flag.png` (`1920x1080`, RGB 24 bits).
   - Se cifran **ambas** imágenes con ImageMagick `-encipher` usando la **misma** `secret.key`:
     ```sh
     magick img/owo.png -encipher secret.key chall/owo.png
     magick flag.png -encipher secret.key chall/uwu.png
     ```

2. **Vulnerabilidad por reutilización de flujo de clave (*many-time pad*):**
   La operación `-encipher` de ImageMagick cifra los píxeles RGB aplicando una función de flujo/permutación dependiente de la clave y la posición del píxel. Al reutilizar exactamente la misma `secret.key` sobre dos imágenes de idénticas dimensiones (`1920x1080`, 3 canales RGB), el flujo pseudoaleatorio $K$ se suma o combina de forma idéntica en ambos archivos:
   $$C_1 = P_{\text{owo}} \oplus K, \qquad C_2 = P_{\text{uwu+flag}} \oplus K$$
   Por lo tanto, al calcular el XOR píxel a píxel entre `chall/owo.png` y `chall/uwu.png`, el flujo $K$ se cancela:
   $$C_1 \oplus C_2 = P_{\text{owo}} \oplus P_{\text{uwu+flag}}$$

3. **Lectura de la flag en `diff.png`:**
   Al guardar `owo ^ uwu` como `diff.png`, el texto rojo dibujado en la coordenada `y = 540` sobresale con claridad sobre la superposición de las dos imágenes base, permitiendo leer la flag completa.

## Procedimiento reproducible

Descomprimir `chall.zip` y ejecutar el siguiente script en Python (`solve.py`) para generar `diff.png`:

```python
import numpy as np
from PIL import Image

owo = np.array(Image.open("chall/owo.png").convert("RGB"))
uwu = np.array(Image.open("chall/uwu.png").convert("RGB"))

assert owo.shape == uwu.shape == (1080, 1920, 3)

diff = Image.fromarray(owo ^ uwu)
diff.save("diff.png")
print("Generado diff.png (1920x1080 RGB). Inspeccionar alrededor de y=540.")
```

Ejecución:

```bash
unzip chall.zip
uv run --with pillow --with numpy python3 solve.py
```

## Resultado

`lactf{zh0ng_l7_x_ch7ld3_b4t_w7th_x0r}`

## Lecciones aprendidas

- Reutilizar una misma clave en un cifrado de flujo o en `magick -encipher` equivale a un *two-time pad*: el XOR de dos salidas cifradas cancela la clave y expone la diferencia de los contenidos originales.
- Incluso cuando las imágenes base son distintas, un texto superpuesto de alto contraste (como rojo sólido) permanece legible tras el XOR.
