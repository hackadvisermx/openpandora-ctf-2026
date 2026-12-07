# 54 — Resurrection Bug

**Categoría:** forensics  
**Puntos:** 150  
**ID CTFd:** 6  

## Objetivo

Recuperar la información eliminada de una rama borrada en el repositorio Git de `stage-golden.zip`.

## Solución

Al ejecutar `git reflog --all` en el repositorio `stage/`, aparece el commit `464f3ca` de la rama eliminada `event-night` (`hosting tonight's event here, just this once`). `git show 464f3ca` muestra `event_scoreboard.txt` con la flag.

## Resultado

`HVM{1b9b45f31e9dc6599843128d}`
