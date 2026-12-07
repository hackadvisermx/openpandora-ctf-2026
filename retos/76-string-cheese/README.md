# 76 — String Cheese

- **Categoría:** `rev`
- **Puntos:** `200`
- **ID CTFd:** `151`

## Objetivo

Analizar el binario `string-cheese_chal` para identificar la cadena secreta esperada por el programa y enviarla al servicio remoto `ctf.openpandora.tech:18147` para obtener la bandera.

## Análisis paso a paso

1. **Identificación del binario:**
   Al ejecutar `file string-cheese_chal`, observamos que se trata de un ejecutable ELF de 64 bits (x86-64), dinámico, compilado con PIE y **sin símbolos eliminados** (*not stripped*).

2. **Extracción de cadenas de texto (`strings`):**
   Al listar las cadenas en `.rodata`, destacan:
   - `What's my favorite flavor of string cheese? `
   - `blueberry`
   - `...how did you know? That isn't even a real flavor...`
   - `Well I guess I should give you the flag now...`
   - `flag.txt`

3. **Verificación mediante desensamblado (`objdump`):**
   Al desensamblar `main` (`0x1214`) e inspeccionar `.rodata`:
   - El programa imprime el mensaje inicial y lee hasta `0x100` bytes desde `stdin` con `fgets`.
   - Elimina el salto de línea final usando `strcspn(buf, "\n")`.
   - Compara directamente la entrada del usuario contra la cadena `"blueberry"` (`0x205d`) mediante `strcmp`.
   - Si `strcmp` devuelve `0`, llama a `print_flag` (`0x1195`), que lee e imprime `flag.txt`.

## Procedimiento reproducible

1. Inspeccionar el binario, sus cadenas y la función `main`:

```bash
file string-cheese_chal
strings string-cheese_chal
objdump -d -M intel string-cheese_chal | grep -A 50 "<main>:"
objdump -s -j .rodata string-cheese_chal
```

2. Enviar la cadena `"blueberry"` al servicio remoto y esperar la respuesta completa antes de cerrar la conexión:

```bash
python3 -c '
import socket
s = socket.create_connection(("ctf.openpandora.tech", 18147), timeout=5)
print(s.recv(4096).decode(errors="replace"), end="")
s.sendall(b"blueberry\n")
while True:
    data = s.recv(4096)
    if not data:
        break
    print(data.decode(errors="replace"), end="")
'
```

## Resultado

`HVM{w5_string_cheese_a2dfcf782a42}`

## Lecciones aprendidas

- Cuando un binario no tiene *stripping*, combinar `strings` con `objdump -d -M intel` permite confirmar en segundos que no existe ofuscación adicional sobre la cadena comparada.
- Al interactuar por TCP con servicios interactivos simples, leer hasta EOF tras enviar la respuesta evita perder la bandera por cierres prematuros del socket.
