# 20 — a hacker's notes

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 42  

## Objetivo

Acceder a la unidad cifrada `hackers-drive.dd` (LUKS v1 Twofish-CBC-plain SHA1) y recuperar las notas cifradas de Joplin.

## Solución

1. Se prueba el rango `hacker000`–`hacker999` con `cryptsetup open --test-passphrase`, encontrando la contraseña `hacker765`.
2. Al montar el volumen, aunque las tablas `notes` de `.config/joplin/database.sqlite` fueron eliminadas con `VACUUM`, la tabla `settings` conserva `encryption.masterPassword = n72ROU9BqbjVOlXKH5Ju`.
3. Con esa contraseña se descifra la clave maestra (`masterKeys[0]`) de `encrypted-notes/info.json` (SJCL AES-256-CCM) y luego la nota `encrypted-notes/b692aaeaf3494fa29121524802940dc2.md` (SJCL AES-128-CCM).

## Resultado

`lactf{S3cUr3_yOUR_C4cH3D_3nCRYP71On_P422woRD2}`
