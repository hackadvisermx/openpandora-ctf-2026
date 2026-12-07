# 20 — a hacker's notes

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 42  

## Objetivo

Acceder al volumen cifrado `hackers-drive.dd` (LUKS v1), investigar los artefactos residuales de Joplin y descifrar las notas almacenadas para recuperar la flag.

## Análisis paso a paso

1. **Descifrado del contenedor LUKS (`hackers-drive.dd`):**
   Al descomprimir `hackers-drive.dd.zip` se obtiene una imagen de disco LUKS v1 (`Twofish-CBC-plain`, `SHA1`). Probar el espacio de contraseñas predecible `hacker000`–`hacker999` mediante `cryptsetup open --test-passphrase` revela rápidamente la contraseña válida: `hacker765`.

2. **Inspección del sistema de archivos montado:**
   Dentro del volumen se encuentran:
   - `note_to_self.txt`: indica que el usuario borró las tablas `notes` y `notes_normalized` de `.config/joplin/database.sqlite` y ejecutó `VACUUM` para limpiar el archivo, confiando en la sincronización cifrada (`encrypted-notes/`).
   - `.bash_history` y `.sqlite_history`: confirman que se ejecutó `DELETE FROM notes`, `VACUUM` y `zerofree` sobre el volumen.
   - `.config/joplin/database.sqlite`: aunque las notas fueron eliminadas de la base de datos local, la tabla `settings` conserva la contraseña maestra en texto claro en la clave `encryption.masterPassword`:
     ```text
     encryption.masterPassword = n72ROU9BqbjVOlXKH5Ju
     ```

3. **Descifrado de la clave maestra de Joplin (`encrypted-notes/info.json`):**
   Joplin utiliza el formato **SJCL** (Stanford Javascript Crypto Library) con AES-CCM y derivación de clave PBKDF2-HMAC-SHA256.
   - En `encrypted-notes/info.json`, el objeto `masterKeys[0].content` contiene un JSON SJCL con `cipher: "aes"`, `mode: "ccm"`, `ks: 256` (256 bits), `ts: 64` (tag de 8 bytes) e `iter: 10000`.
   - En SJCL AES-CCM, la longitud del *nonce* es `15 - L`, donde `L` (entre 2 y 4) se calcula según la longitud del texto plano (`ol = len(ct) - ts`), tomando los primeros `15 - L` bytes del `iv` decodificado en Base64.
   - Al descifrar `masterKeys[0].content` con la contraseña `n72ROU9BqbjVOlXKH5Ju` se obtiene la clave maestra de 512 caracteres.

4. **Descifrado de la nota (`b692aaeaf3494fa29121524802940dc2.md`):**
   El archivo `encrypted-notes/b692aaeaf3494fa29121524802940dc2.md` contiene el campo `encryption_cipher_text` con el prefijo de cabecera Joplin (`JED01...`) seguido de otro bloque JSON SJCL (`ks: 128`, `ts: 64`, `iter: 101`). Al descifrarlo usando la clave maestra recuperada en el paso anterior, aparece el contenido de la nota codificado con *URL-encoding*, incluyendo la flag.

## Procedimiento reproducible

### 1. Desbloqueo y montaje de LUKS (en Linux con `cryptsetup`)

```bash
unzip hackers-drive.dd.zip
for i in $(seq -w 0 999); do
  if printf "hacker%s" "$i" | cryptsetup open --test-passphrase hackers-drive.dd 2>/dev/null; then
    echo "Passphrase encontrada: hacker$i"
    break
  fi
done

sudo cryptsetup open hackers-drive.dd hacker_vol <<< "hacker765"
mkdir -p mnt
sudo mount -o ro /dev/mapper/hacker_vol mnt
```

### 2. Extracción de la contraseña maestra y descifrado SJCL

Consulta en SQLite:

```bash
sqlite3 mnt/.config/joplin/database.sqlite \
  "SELECT key, value FROM settings WHERE key = 'encryption.masterPassword';"
```

Script en Python (`solve.py`) para descifrar `info.json` y la nota `b692aaeaf3494fa29121524802940dc2.md`:

```python
import base64
import hashlib
import json
import sqlite3
import urllib.parse
from Crypto.Cipher import AES


def sjcl_decrypt(obj: dict, password: str) -> bytes:
    salt = base64.b64decode(obj["salt"])
    iv = base64.b64decode(obj["iv"])
    ct = base64.b64decode(obj["ct"])
    ks = obj["ks"] // 8
    ts = obj["ts"] // 8
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, obj["iter"], ks)

    ol = len(ct) - ts
    L = 2
    while L < 4 and (ol >> (8 * L)) > 0:
        L += 1
    nonce = iv[: 15 - L]

    cipher = AES.new(key, AES.MODE_CCM, nonce=nonce, mac_len=ts)
    if obj.get("adata"):
        cipher.update(obj["adata"].encode())
    return cipher.decrypt_and_verify(ct[:-ts], ct[-ts:])


# 1. Leer encryption.masterPassword desde database.sqlite
conn = sqlite3.connect("extracted/.config/joplin/database.sqlite")
row = conn.execute(
    "SELECT value FROM settings WHERE key = 'encryption.masterPassword'"
).fetchone()
master_password = row[0]
print("masterPassword:", master_password)

# 2. Descifrar masterKeys[0] en info.json
with open("extracted/encrypted-notes/info.json", "r", encoding="utf-8") as f:
    info = json.load(f)
mk_obj = json.loads(info["masterKeys"][0]["content"])
master_key = sjcl_decrypt(mk_obj, master_password).decode("utf-8")

# 3. Descifrar la nota objetivo
with open(
    "extracted/encrypted-notes/b692aaeaf3494fa29121524802940dc2.md",
    "r",
    encoding="utf-8",
) as f:
    for line in f:
        if line.startswith("encryption_cipher_text:"):
            raw = line.split("encryption_cipher_text:", 1)[1].strip()
            note_obj = json.loads(raw[raw.index("{") :])
            plaintext = sjcl_decrypt(note_obj, master_key).decode("utf-8")
            print(urllib.parse.unquote(plaintext))
```

Ejecución:

```bash
uv run --with pycryptodome python3 solve.py
```

## Resultado

`lactf{S3cUr3_yOUR_C4cH3D_3nCRYP71On_P422woRD2}`

## Lecciones aprendidas

- Eliminar registros o ejecutar `VACUUM` en una base de datos no protege los secretos si las credenciales de cifrado (`encryption.masterPassword`) permanecen cacheadas en la tabla de configuración.
- El formato SJCL AES-CCM trunca el IV a `15 - L` bytes según el tamaño del mensaje; implementar correctamente esa regla permite descifrar artefactos de Joplin de forma directa en Python sin instalar la aplicación cliente.
