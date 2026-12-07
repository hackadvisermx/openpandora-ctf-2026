# 88 — Finals Simulator

- **Categoría:** `rev`
- **Puntos:** `300`
- **ID CTFd:** `150`

## Objetivo

Analizar el binario ELF `finals-simulator_chal` para recuperar las tres respuestas esperadas por el evaluador y enviarlas al servicio `ctf.openpandora.tech:18146` para obtener la bandera.

## Análisis paso a paso

1. **Inspección de `main` (`0x1244`) con `objdump`:**
   El binario es un ELF de 64 bits con PIE y símbolos intactos que evalúa tres preguntas secuenciales antes de llamar a `print_flag()` (`0x11c5`):

2. **Pregunta #1 (`0x125b`–`0x12df`):**
   Lee una línea con `fgets`, elimina el `\n` con `strcspn` y compara mediante `strcmp` contra la cadena `"six"` en `.rodata` (`0x2080`).

3. **Pregunta #2 (`0x12e4`–`0x1343`):**
   Lee un entero con signo (`%d`) y verifica `(var + 0x58) * 0x2a == 0x2179556a`, es decir, `(var + 88) * 42 == 561599850`. Despejando: `561599850 // 42 - 88 = 13371337`.

4. **Pregunta #3 (`0x1348`–`0x1434`):**
   Transforma cada carácter `c` de la entrada mediante `(c * 17) % 253` (`mod = 0xfd` en `0x4094`) y compara con `enc` (`0x4080`, 19 bytes). Como $\gcd(17, 253) = 1$, multiplicamos cada byte de `enc` por $17^{-1} \bmod 253 = 134$ para recuperar `"it's a log cabin!!!"`.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py`:

```python
#!/usr/bin/env python3
import socket

HOST = "ctf.openpandora.tech"
PORT = 18146

ENC = bytes.fromhex("0ec99db82683264174e926a583940e63373737")
MOD = 0xFD  # 253


def solve() -> None:
    ans1 = "six"
    ans2 = str(0x2179556A // 0x2A - 0x58)  # 13371337
    inv = pow(17, -1, MOD)  # 134
    ans3 = bytes((b * inv) % MOD for b in ENC).decode()  # "it's a log cabin!!!"

    for ans in (ans1, ans2, ans3):
        print(f"Answer: {ans}")

    with socket.create_connection((HOST, PORT), timeout=10) as s:
        for ans in (ans1, ans2, ans3):
            prompt = s.recv(4096).decode(errors="replace")
            print(prompt, end="")
            print(ans)
            s.sendall((ans + "\n").encode())

        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            print(chunk.decode(errors="replace"), end="")


if __name__ == "__main__":
    solve()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{w5_finals_simulator_aedea19b6f43}`

## Lecciones aprendidas

- En binarios sin *stripping*, combinar `objdump -d -M intel` sobre `main` con `objdump -s -j .rodata -j .data` permite extraer constantes aritméticas y arreglos cifrados en pocos minutos.
- Toda transformación lineal $c \mapsto (a \cdot c) \bmod m$ con $\gcd(a, m) = 1$ es directamente invertible usando el inverso modular $a^{-1} \bmod m$.
