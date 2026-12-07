# 28 — cat bomb!

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 51  

## Objetivo

Recuperar el mensaje oculto en los metadatos EXIF de la imagen `cat-bomb.jpeg`.

## Análisis paso a paso

1. **Inspección de metadatos EXIF:**
   Al ejecutar `exiftool cat-bomb.jpeg`, aparecen dos campos relevantes:
   - `Image Description`: `Perfect shot of the orange towers. Ruined. See the comment for what the camera thought.`
   - `User Comment`: `SFZNe2IwMG1fZzAzc190aDNfazF0dHl9`

2. **Decodificación del comentario:**
   El valor de `User Comment` es una cadena codificada en Base64 (`SFZNe2IwMG1fZzAzc190aDNfazF0dHl9`). Al decodificarla se obtiene la flag en formato `HVM{...}`.

## Procedimiento reproducible

Con `exiftool` y `base64` en terminal:

```bash
exiftool cat-bomb.jpeg | grep -E "Image Description|User Comment"
exiftool -s3 -UserComment cat-bomb.jpeg | base64 -d && echo
```

Alternativa en Python:

```python
import base64
import subprocess

comment = subprocess.check_output(
    ["exiftool", "-s3", "-UserComment", "cat-bomb.jpeg"],
    text=True,
).strip()
print("User Comment:", comment)
print("Flag:", base64.b64decode(comment).decode("utf-8"))
```

## Resultado

`HVM{b00m_g03s_th3_k1tty}`

## Lecciones aprendidas

- Al igual que en otros retos de metadatos JPEG, `ImageDescription` suele actuar como pista explícita hacia `UserComment`.
- Extraer etiquetas concretas con `exiftool -s3 -<Tag>` facilita automatizar la decodificación en *pipelines* de terminal o Python.
