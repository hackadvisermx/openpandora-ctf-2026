# 02 — Hash Mismatch

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 2  
**Archivo(s):** `hash-mismatch.zip` (`receipt.enc`)

## Objetivo

Descifrar el archivo `receipt.enc` (213 bytes), cifrado mediante XOR con clave corta repetida, aprovechando el formato conocido del encabezado de recibos (`# RECEIPT -- `).

## Análisis paso a paso

1. **Ataque de texto plano conocido (Known-Plaintext Attack):** en un cifrado XOR con clave repetida de longitud $L$, cada byte cifrado cumple $C_i = P_i \oplus K_{i \bmod L}$. Si se conoce un prefijo del texto plano (crib), es posible recuperar directamente los primeros bytes de la clave haciendo $K_i = C_i \oplus P_i$.
2. **Aplicación del crib:** usando el encabezado esperado `# RECEIPT -- ` (13 bytes) contra los primeros 13 bytes de `receipt.enc`:
   ```python
   bytes(a ^ b for a, b in zip(data[:13], b"# RECEIPT -- "))
   ```
   se observa que los bytes en las posiciones `8..12` repiten exactamente los bytes de las posiciones `0..4`:
   - `K[0:8]` = `b'\n\x97=ixK2\xd1'`
   - `K[8:13]` = `b'\n\x97=ix'`
3. **Determinación de la longitud de clave:** la repetición exacta a partir del índice 8 confirma que la clave tiene una longitud de **8 bytes** (`\n\x97=ixK2\xd1`).
4. **Descifrado completo:** aplicando la clave de 8 bytes de forma cíclica sobre los 213 bytes de `receipt.enc` se obtiene el texto íntegro del recibo con la flag.

## Procedimiento reproducible

Descomprimir el archivo y ejecutar el script en Python:

```bash
unzip -o hash-mismatch.zip
python3 - <<'EOF'
with open("receipt.enc", "rb") as f:
    data = f.read()

crib = b"# RECEIPT -- "
keystream = bytes(a ^ b for a, b in zip(data[:len(crib)], crib))
print("Keystream parcial (13 bytes):", keystream)

# Se verifica periodicidad de 8 bytes
key = keystream[:8]
assert keystream[8:] == key[:len(keystream) - 8], "La clave no es periódica de 8 bytes"
print("Clave recuperada (8 bytes):", key)

plaintext = bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))
print("\n--- Contenido descifrado ---")
print(plaintext.decode("utf-8"))
EOF
```

## Resultado

`HVM{5a0218e7c0fad2366b706e39}`

## Lecciones aprendidas

- El cifrado XOR con clave repetida es vulnerable de forma inmediata ante ataques de texto plano conocido (cribs), incluso si la clave es aleatoria, siempre que la longitud del crib supere o iguale el tamaño de la clave.
- Los encabezados fijos o metadatos estructurados reducen la entropía efectiva y exponen el flujo de clave.
