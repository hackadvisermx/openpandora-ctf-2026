# 22 — hike to where?

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 44  

## Objetivo

Identificar el punto de interés (POI en Google Maps) donde fue tomada la fotografía `picture.jpg` y formatear su nombre en la flag `lactf{...}`.

## Análisis paso a paso

1. **Verificación de metadatos EXIF:**
   Al inspeccionar `picture.jpg` con `exiftool`, se observa una imagen JPEG de `1801x2598` píxeles sin etiquetas GPS ni comentarios de cámara (`ExifTool` muestra únicamente dimensiones y propiedades de codificación Baseline DCT). Esto confirma que el reto es puramente de **OSINT visual**.

2. **Análisis visual e identificación de contexto:**
   - La fotografía muestra a un excursionista junto a una formación rocosa característica con oquedades que recuerdan a una calavera (*Skull Rock*), típica del sur de California (zona de Los Ángeles / Santa Monica Mountains / Joshua Tree).
   - Al realizar búsqueda inversa de imágenes o identificar a la persona en la fotografía (el profesor **Carey Nachenberg**, docente de Ciencias de la Computación en UCLA y colaborador habitual de ACM at UCLA, organizadores de LA CTF), se localizan publicaciones públicas de la excursión (*hike*) donde aparece exactamente la misma fotografía en **Skull Rock** (Temescal Canyon / Pacific Palisades, Los Ángeles).

3. **Normalización del formato de flag:**
   Siguiendo la convención de nombres en minúsculas y guiones bajos (`lactf{...}`), el punto de interés `Skull Rock` corresponde a `lactf{skull_rock}`.

## Procedimiento reproducible

1. Verificar ausencia de metadatos GPS en `picture.jpg`:

```bash
exiftool picture.jpg
```

2. Realizar búsqueda inversa de la imagen (`picture.jpg`) en Google Images / Yandex / TinEye o buscar referencias a excursiones de Carey Nachenberg (UCLA), confirmando la ubicación **Skull Rock** en Google Maps.

## Resultado

`lactf{skull_rock}`

## Lecciones aprendidas

- Cuando una imagen carece de metadatos EXIF/GPS, el contexto del evento (en este caso LA CTF / UCLA) combinado con búsqueda inversa de imágenes y reconocimiento de formaciones geológicas permite triangular la ubicación exacta.
