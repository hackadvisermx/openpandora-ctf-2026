# 54 — Resurrection Bug

**Categoría:** forensics  
**Puntos:** 150  
**ID CTFd:** 6  

## Objetivo

Recuperar la información eliminada de una rama borrada en el repositorio Git contenido en `stage-golden.zip`.

## Análisis paso a paso

1. **Inspección del repositorio `stage/`:** Tras descomprimir `stage-golden.zip`, la rama `main` únicamente muestra commits recientes (`postmortem: nothing happened` en `14ea818`, `hall colliders` en `9831308` y `golden template v1` en `88d92d5`).
2. **Consulta del registro de referencias (`reflog`):** Aunque la rama `event-night` fue eliminada, Git conserva localmente el historial de movimientos de `HEAD` mientras no se ejecute recolección de basura (`git gc`). Al ejecutar `git reflog --all` aparece el commit huérfano `464f3ca` (`HEAD@{2}: commit: hosting tonight's event here, just this once`).
3. **Inspección del commit recuperado:** Al consultar el contenido del commit `464f3ca` mediante `git show 464f3ca`, se observa la creación del archivo `event_scoreboard.txt`, que contiene la flag en la línea `admin note:`.

## Procedimiento reproducible

```bash
unzip -o stage-golden.zip
cd stage
git reflog --all
git show 464f3ca
git show 464f3ca:event_scoreboard.txt
```

Salida relevante de `git show 464f3ca:event_scoreboard.txt`:

```text
live event on golden shell (oops)
admin note: HVM{1b9b45f31e9dc6599843128d}
```

## Resultado

`HVM{1b9b45f31e9dc6599843128d}`

## Lecciones aprendidas

- Eliminar una rama en Git (`git branch -D`) solo borra la referencia simbólica; los objetos de commit permanecen accesibles a través de `git reflog` o `git fsck --lost-found` hasta que caducan y son purgados por `git gc`.
- Nunca debe almacenarse información sensible en commits de un repositorio, ya que el historial y los objetos huérfanos pueden recuperarse fácilmente.
