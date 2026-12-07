# 10 — selamat pagi

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 27  

## Objetivo

Descifrar `message.txt`, texto en indonesio cifrado con sustitución monoalfabética.

## Solución

A partir del prefijo `bkvim{` → `lactf{` y palabras comunes en indonesio (`Ini adalah pesan yang aman dengan sempurna...`), se reconstruye la tabla de sustitución completa.

## Resultado

`lactf{selamat_pagi_apakah_kamu_suka_analisis_frekuensi}`
