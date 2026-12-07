# 84 — mint-ledger

- **Categoría:** `crypto`
- **Puntos:** `300`
- **ID CTFd:** `101`

## Objetivo

Reconstruir el número de serie maestro en ASCII (*big-endian*) a partir de sus residuos módulo ocho troqueles coprimos entre sí en `c08_mint_ledger_event_open_01.json` aplicando el **Teorema Chino del Resto (CRT)**.

## Análisis paso a paso

1. **Sistema de congruencias:**
   `c08_mint_ledger_event_open_01.json` contiene 8 pares `(assay_residue, die_modulus)` que definen el sistema $M \equiv r_i \pmod{m_i}$ para $i = 1 \dots 8$.

2. **Verificación de coprimalidad:**
   El Teorema Chino del Resto garantiza una solución única $M \in [0, N)$ con $N = \prod_{i=1}^8 m_i$ siempre que $\gcd(m_i, m_j) = 1$ para todo $i \neq j$. Verificamos que los 8 módulos son coprimos dos a dos.

3. **Reconstrucción mediante CRT:**
   Para cada congruencia calculamos el producto parcial $N_i = N / m_i$ y su inverso modular $y_i = N_i^{-1} \bmod m_i$, y sumamos $M = \left(\sum_{i=1}^8 r_i \cdot N_i \cdot y_i\right) \bmod N$.

4. **Verificación y decodificación:**
   Comprobamos que $M \bmod m_i = r_i$ para los 8 ensayos y convertimos $M$ a bytes en orden *big-endian* para obtener la bandera en ASCII.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` junto a `c08_mint_ledger_event_open_01.json`:

```python
#!/usr/bin/env python3
"""Solver for 1912 Mint Assay Ledger (Chinese Remainder Theorem)."""

import json
import math
from pathlib import Path


def chinese_remainder_theorem(residues: list[int], moduli: list[int]) -> int:
    """Reconstruye el único entero no negativo M < prod(moduli) mediante CRT."""
    total_modulus = math.prod(moduli)
    result = 0

    for residue, modulus in zip(residues, moduli):
        partial_product = total_modulus // modulus
        inverse = pow(partial_product, -1, modulus)
        result = (result + residue * partial_product * inverse) % total_modulus

    return result


def main() -> None:
    data_path = Path(__file__).resolve().parent / "c08_mint_ledger_event_open_01.json"
    data = json.loads(data_path.read_text(encoding="utf-8"))

    assays = data["assays"]
    moduli = [entry["die_modulus"] for entry in assays]
    residues = [entry["assay_residue"] for entry in assays]

    for i in range(len(moduli)):
        for j in range(i + 1, len(moduli)):
            if math.gcd(moduli[i], moduli[j]) != 1:
                raise ValueError(f"Moduli {moduli[i]} and {moduli[j]} are not coprime")

    m = chinese_remainder_theorem(residues, moduli)

    for residue, modulus in zip(residues, moduli):
        assert m % modulus == residue, f"Failed congruence mod {modulus}"

    byte_length = (m.bit_length() + 7) // 8
    flag = m.to_bytes(byte_length, "big").decode("ascii")
    print(flag)


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`HVM{752c36d41c2bffc9729b0cdf}`

## Lecciones aprendidas

- Cuando un entero grande se reduce módulo varios números coprimos cuyo producto supera el tamaño del secreto, el Teorema Chino del Resto reconstruye exactamente el valor original sin pérdida de información.
- En Python 3.8+, `pow(a, -1, m)` calcula el inverso modular directamente y simplifica implementaciones limpias del CRT.
