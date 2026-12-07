# 70 — Receipt Checker

**Categoría:** rev  
**Puntos:** 200  
**ID CTFd:** 8  

## Objetivo

Recuperar la flag validada por `checker.py` a partir de sus hashes SHA-256 almacenados.

## Solución

`checker.py` divide el cuerpo de 24 caracteres en 6 bloques independientes de 4 caracteres y compara el SHA-256 sin sal de cada bloque contra `_T[0..5]`. Dado el alfabeto de 37 caracteres (`a-z`, `0-9`, `_`), cada bloque tiene $37^4 = 1{,}874{,}161$ candidatos, por lo que se recuperan los 6 bloques (`2c84`, `cf3c`, `9ae7`, `8f0a`, `fec0`, `103e`) por búsqueda exhaustiva local.

## Resultado

`HVM{2c84cf3c9ae78f0afec0103e}`
