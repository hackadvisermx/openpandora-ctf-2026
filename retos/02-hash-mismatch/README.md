# 02 — Hash Mismatch

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 2  

## Objetivo

Descifrar `receipt.enc` (cifrado con XOR de clave corta repetida), sabiendo que todo recibo comienza con `# RECEIPT -- `.

## Solución

Al aplicar XOR entre los primeros 13 bytes de `receipt.enc` y el texto conocido `# RECEIPT -- `, se observa una clave periódica de 8 bytes: `\x0a\x97=ixK2\xd1`.

```python
data = open("receipt.enc", "rb").read()
crib = b"# RECEIPT -- "
key = bytes(a ^ b for a, b in zip(data[:8], crib[:8]))
dec = bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))
print(dec.decode())
```

## Resultado

`HVM{5a0218e7c0fad2366b706e39}`
