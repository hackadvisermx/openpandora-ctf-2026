# 17 — CATS!

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 37  

## Objetivo

Encontrar el nombre del lugar oculto por la cámara en los metadatos de la imagen `CATS.jpeg`.

## Análisis paso a paso

1. **Inspección inicial del archivo:**
   El reto entrega únicamente la imagen `CATS.jpeg`. En retos de miscelánea/forense sobre imágenes JPEG, el primer paso es revisar sus metadatos EXIF para detectar comentarios, coordenadas o etiquetas personalizadas.

2. **Lectura de metadatos EXIF:**
   Al ejecutar `exiftool CATS.jpeg` (filtrando por descripciones y comentarios), aparecen dos campos relevantes:
   - `Image Description`: `Cat heaven, visiting day. The name of this place is in the comment the camera left.`
   - `User Comment`: `SFZNe24xbjNfbDF2M3NfbjBfczNjcjN0c30=`

3. **Decodificación del comentario:**
   La cadena `SFZNe24xbjNfbDF2M3NfbjBfczNjcjN0c30=` termina en `=` y utiliza el alfabeto Base64. Al decodificarla en Base64 se obtiene directamente la flag en formato `HVM{...}`.

## Procedimiento reproducible

Con `exiftool` y `base64` en terminal:

```bash
exiftool CATS.jpeg | grep -E "Image Description|User Comment"
exiftool -s3 -UserComment CATS.jpeg | base64 -d && echo
```

Alternativa autocontenida en Python (leyendo el segmento EXIF sin dependencias externas, o usando `exiftool` desde `subprocess`):

```python
import base64
import subprocess

comment = subprocess.check_output(
    ["exiftool", "-s3", "-UserComment", "CATS.jpeg"],
    text=True,
).strip()
print("User Comment:", comment)
print("Flag:", base64.b64decode(comment).decode())
```

## Resultado

`HVM{n1n3_l1v3s_n0_s3cr3ts}`

## Lecciones aprendidas

- Las cámaras y herramientas de edición pueden almacenar información sensible en campos EXIF como `ImageDescription` y `UserComment`.
- Verificar siempre los metadatos completos de archivos multimedia antes de pasar a técnicas de esteganografía más complejas.
