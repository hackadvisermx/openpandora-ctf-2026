# 47 — Registry Sheet

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 92  

## Objetivo

Encontrar la información oculta en `court_service_registry.xlsx`.

## Solución

Al descomprimir el archivo `.xlsx` e inspeccionar `xl/workbook.xml`, aparece una segunda hoja `vale_basement` con `state="veryHidden"`. En `xl/worksheets/sheet2.xml` se encuentran los 7 fragmentos ordenados (`0`..`6`) que forman la flag.

## Resultado

`HVM{v4l3s_r3g1stry_h4s_4_b4s3m3nt}`
