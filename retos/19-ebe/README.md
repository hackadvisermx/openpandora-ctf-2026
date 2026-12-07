# 19 — EBE

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 40  

## Objetivo

Recuperar la flag exfiltrada por UDP en la captura `EBE.pcap`, filtrando los paquetes falsos o inyectados según la especificación de la RFC 3514.

## Análisis paso a paso

1. **Interpretación del título y la RFC 3514:**
   El título **EBE** hace referencia a *Evil Bit Exfiltration* (RFC 3514, *"The Security Flag in the IPv4 Header"*). En la cabecera IPv4, los bytes 6–7 (en orden de red, *big-endian*) contienen los 3 bits de *Flags* seguidos de 13 bits de *Fragment Offset*. El bit más significativo (`0x8000`) es el bit reservado que la RFC 3514 define humorísticamente como el **Evil Bit**: `1` indica un paquete con intención maliciosa/inyectada y `0` un paquete legítimo.

2. **Estructura de `EBE.pcap`:**
   La captura tiene cabecera global PCAP estándar (`magic = 0xa1b2c3d4`, `linktype = 1` para Ethernet). Cada paquete contiene:
   - Cabecera Ethernet de 14 bytes (`EtherType = 0x0800` para IPv4).
   - Cabecera IPv4 de longitud `IHL * 4` bytes (en los bytes 6–7 se evalúa `flags_frag & 0x8000`).
   - Cabecera UDP de 8 bytes (`protocol == 17`), seguida del payload UDP.

3. **Filtrado de paquetes:**
   Al recorrer los paquetes UDP en `EBE.pcap` (55 con *Evil Bit* en `0` y 253 con *Evil Bit* en `1`), descartamos aquellos donde `(flags_frag & 0x8000) != 0` y concatenamos únicamente el payload UDP de los 55 paquetes limpios, revelando la flag completa.

## Procedimiento reproducible

Script autocontenido en Python (sin dependencias externas, usando únicamente `struct`) para analizar `EBE.pcap` y extraer la flag:

```python
import struct

with open("EBE.pcap", "rb") as f:
    data = f.read()

magic, vmaj, vmin, tz, sigfigs, snaplen, linktype = struct.unpack("<IHHIIII", data[:24])
assert magic == 0xA1B2C3D4 and linktype == 1

pos = 24
clean_payload = bytearray()
clean_count = 0
evil_count = 0

while pos + 16 <= len(data):
    ts_sec, ts_usec, incl_len, orig_len = struct.unpack("<IIII", data[pos : pos + 16])
    pos += 16
    pkt = data[pos : pos + incl_len]
    pos += incl_len

    eth_type = struct.unpack("!H", pkt[12:14])[0]
    if eth_type != 0x0800:  # Solo IPv4
        continue

    ip = pkt[14:]
    ihl = (ip[0] & 0x0F) * 4
    proto = ip[9]
    flags_frag = struct.unpack("!H", ip[6:8])[0]
    evil_bit = (flags_frag & 0x8000) != 0

    if proto == 17:  # UDP
        udp_payload = ip[ihl + 8 :]
        if evil_bit:
            evil_count += 1
        else:
            clean_count += 1
            clean_payload.extend(udp_payload)

print(f"Paquetes limpios: {clean_count}, Paquetes con Evil Bit: {evil_count}")
print("Flag:", clean_payload.decode("utf-8"))
```

Ejecución:

```bash
python3 solve.py
```

## Resultado

`lactf{3V1L_817_3xf1l7R4710N_4_7H3_W1N_51D43c8000034d0c}`

## Lecciones aprendidas

- El análisis binario directo de cabeceras PCAP/IPv4/UDP en Python permite inspeccionar bits específicos (como el bit reservado `0x8000` de la RFC 3514) sin depender de herramientas externas.
- Las referencias a RFCs clásicas o *April Fools' RFCs* suelen ser pistas directas sobre qué campo de protocolo actúa como discriminador en retos de tráfico de red.
