# 42 — 1000xREV

**Categoría:** rev  
**Puntos:** 100  
**ID CTFd:** 72  

## Objetivo

Analizar el binario ELF `1000xREV` y recuperar la flag sin esperar los retardos `sleep(1)` por cada bit verificado.

## Análisis paso a paso

1. **Descodificación de dominios en `.rodata`:**
   En `main` (`0x12e0`), el binario invoca tres rutinas auxiliares (`update1` en `0x18f0`, `update2` en `0x1950` y `update3` en `0x19c0`) para decodificar en pila las cadenas ofuscadas procedentes de `.rodata`:
   - `ns1.rev.openpandora.tech` (resuelta mediante `gethostbyname` a `15.235.50.63`).
   - `len.rev.openpandora.tech`, cuya consulta DNS `TXT` devuelve la longitud esperada (`34` caracteres, `272` bits).
   - `%d.rev.openpandora.tech`, usada para consultar los nodos de verificación.

2. **Lista enlazada sobre registros DNS `TXT`:**
   El binario inicializa una conexión UDP al puerto `53` de `15.235.50.63` usando `res_nquery` y recorre una lista enlazada de `272` registros `TXT` empezando por el nodo inicial. Cada respuesta `TXT` tiene el formato:
   ```text
   <siguiente_id>;<indice_bit>,<bit_esperado>
   ```
   Entre cada bit consultado, el programa ejecuta `sleep(1)` (`0x12d4`), lo que tardaría casi 5 minutos en completarse normalmente.

3. **Extracción directa:**
   Consultando directamente los `272` registros `TXT` de `<id>.rev.openpandora.tech` contra el servidor DNS `15.235.50.63:53` sin `sleep(1)`, y ensamblando los bits en orden MSB-first (`bit_idx // 8`, bit `7 - (bit_idx % 8)`), se reconstruyen los 34 bytes de la flag.

## Procedimiento reproducible

1. Inspeccionar el desensamblado (`disasm.txt`) para localizar las llamadas a `update1`/`update2`/`update3`, las consultas DNS y `sleep@plt`:

```bash
grep -nE "<main>:|<update|sleep" disasm.txt
```

2. Con conectividad al servidor DNS del reto (`15.235.50.63`), ejecutar el siguiente script en Python (requiere `dnspython`) para recorrer los 272 registros `TXT` sin retardos y reconstruir la flag:

```python
#!/usr/bin/env python3
import dns.resolver

resolver = dns.resolver.Resolver(configure=False)
resolver.nameservers = ["15.235.50.63"]

def query_txt(name: str) -> str:
    ans = resolver.resolve(name, "TXT")
    return ans[0].strings[0].decode()

length = int(query_txt("len.rev.openpandora.tech"))
bits = [0] * (length * 8)

cur = "0"
for _ in range(length * 8):
    nxt, pair = query_txt(f"{cur}.rev.openpandora.tech").split(";")
    bit_idx, bit_val = map(int, pair.split(","))
    bits[bit_idx] = bit_val
    cur = nxt

flag = bytes(
    sum(bits[i * 8 + b] << (7 - b) for b in range(8))
    for i in range(length)
)
print(flag.decode())
```

## Resultado

`HVM{0n3_byt3_4t_4_t1m3_1000_t1m3s}`

## Lecciones aprendidas

- Cuando un binario delega la lógica de verificación a consultas de red periódicas intercaladas con `sleep(1)`, resulta mucho más eficiente replicar el protocolo de consultas en Python que parchar o esperar la ejecución completa del binario.
- Al reconstruir bytes a partir de índices de bit, es fundamental confirmar en el desensamblado si el empaquetado es MSB-first o LSB-first.
