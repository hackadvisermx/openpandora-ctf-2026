# 80 — the-three-sat-problem

- **Categoría:** `rev`
- **Puntos:** `250`
- **ID CTFd:** `107`

## Objetivo

Analizar el binario `three_sat_problem`, extraer simbólicamente el circuito booleano lineal de su función verificadora (`0x1289`–`0x12981`), convertirlo a forma normal conjuntiva (CNF) y resolver la instancia SAT de 1,279 variables para reconstruir los 320 bits de la bandera.

## Análisis paso a paso

1. **Estructura de `main` (`0x1090`):**
   - Lee hasta `0x500` bytes en el búfer `.bss` ubicado en `0x15060`.
   - Verifica que `strlen(buf) == 0x4ff` (1,279 caracteres) y que todos sean `'0'` o `'1'`.
   - Llama a la función verificadora en `0x1289` y comprueba dos condiciones: que devuelva `al != 0` y que `buf[754]` (`0x15352 - 0x15060`) tenga el bit 0 encendido (`'1'`).
   - Si ambas se cumplen, lee 320 enteros `int32_t` de `.rodata` (`0x13080`), toma el bit 0 de `buf[idx]` para reconstruir los 40 bytes de la bandera y la imprime.

2. **Circuito booleano sin ramificaciones (`0x1289`–`0x12981`):**
   El desensamblado consta de 13,801 instrucciones sin saltos ni llamadas, compuestas exclusivamente por `mov`, `and`, `or`, `not` y `xor` (además del prólogo y epílogo). Por ello, el bit 0 de cada registro y variable de pila es una función booleana pura de los 1,279 bits de entrada.

3. **Extracción simbólica con Capstone y resolución DPLL:**
   - Ejecutando simbólicamente el rango `0x1289`–`0x12982` con `capstone`, obtenemos el AST booleano resultante en `rax`.
   - Al aplanar los nodos `AND` superiores y normalizar mediante leyes de De Morgan (incluyendo la cláusula unitaria `buf[754] = True`), obtenemos 2,878 cláusulas CNF sobre 1,279 variables.
   - Un solucionador DPLL con propagación unitaria encuentra una asignación válida en ~0.06 s, con la cual el binario imprime la bandera.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` en el entorno Linux/Docker con `capstone` instalado (`pip install capstone`):

```python
#!/usr/bin/env python3
"""
Solver for the-three-sat-problem (rev, 250 pts).
Symbolically extracts the straight-line boolean circuit from 0x1289..0x12981,
converts it to CNF clauses, solves via DPLL with unit propagation,
and reconstructs the 40-byte flag from the index table at 0x13080.
"""

import struct
import subprocess
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_OP_REG, X86_OP_IMM, X86_OP_MEM

BINARY_PATH = "./three_sat_problem"
CHECKER_START = 0x1289
CHECKER_END = 0x12982
BUF_ADDR = 0x15060
BUF_LEN = 0x4FF  # 1279 bits
FLAG_INDICES_ADDR = 0x13080
EXTRA_TRUE_IDX = 0x15352 - BUF_ADDR  # 754

REG_MAP = {
    "rax": "rax", "eax": "rax", "ax": "rax", "al": "rax",
    "rbx": "rbx", "ebx": "rbx", "bx": "rbx", "bl": "rbx",
    "rcx": "rcx", "ecx": "rcx", "cx": "rcx", "cl": "rcx",
    "rdx": "rdx", "edx": "rdx", "dx": "rdx", "dl": "rdx",
    "rsi": "rsi", "esi": "rsi", "si": "rsi", "sil": "rsi",
    "rdi": "rdi", "edi": "rdi", "di": "rdi", "dil": "rdi",
    "rbp": "rbp", "ebp": "rbp", "bp": "rbp", "bpl": "rbp",
    "rsp": "rsp", "esp": "rsp", "sp": "rsp", "spl": "rsp",
    "r8": "r8", "r8d": "r8", "r8w": "r8", "r8b": "r8",
    "r9": "r9", "r9d": "r9", "r9w": "r9", "r9b": "r9",
    "r10": "r10", "r10d": "r10", "r10w": "r10", "r10b": "r10",
    "r11": "r11", "r11d": "r11", "r11w": "r11", "r11b": "r11",
    "r12": "r12", "r12d": "r12", "r12w": "r12", "r12b": "r12",
    "r13": "r13", "r13d": "r13", "r13w": "r13", "r13b": "r13",
    "r14": "r14", "r14d": "r14", "r14w": "r14", "r14b": "r14",
    "r15": "r15", "r15d": "r15", "r15w": "r15", "r15b": "r15",
}


def mk_not(a):
    if a[0] == "CONST":
        return ("CONST", 1 - a[1])
    if a[0] == "NOT":
        return a[1]
    return ("NOT", a)


def mk_and(a, b):
    if a == ("CONST", 0) or b == ("CONST", 0):
        return ("CONST", 0)
    if a == ("CONST", 1):
        return b
    if b == ("CONST", 1):
        return a
    return ("AND", a, b)


def mk_or(a, b):
    if a == ("CONST", 1) or b == ("CONST", 1):
        return ("CONST", 1)
    if a == ("CONST", 0):
        return b
    if b == ("CONST", 0):
        return a
    return ("OR", a, b)


def extract_ast(data: bytes):
    code = data[CHECKER_START:CHECKER_END]
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    md.detail = True

    regs, stack = {}, {}

    def get_op(insn, op):
        if op.type == X86_OP_REG:
            return regs[REG_MAP[insn.reg_name(op.reg)]]
        if op.type == X86_OP_IMM:
            return ("CONST", op.imm & 1)
        if op.type == X86_OP_MEM:
            base = insn.reg_name(op.mem.base) if op.mem.base else None
            if base == "rip":
                return ("VAR", insn.address + insn.size + op.mem.disp - BUF_ADDR)
            if base == "rsp":
                return stack[op.mem.disp]
        raise ValueError(f"Unexpected operand at {hex(insn.address)}")

    def set_op(insn, op, val):
        if op.type == X86_OP_REG:
            regs[REG_MAP[insn.reg_name(op.reg)]] = val
        elif op.type == X86_OP_MEM:
            stack[op.mem.disp] = val

    for insn in md.disasm(code, CHECKER_START):
        m = insn.mnemonic
        if m in ("push", "pop", "sub", "add", "ret"):
            continue
        ops = insn.operands
        if m == "mov":
            set_op(insn, ops[0], get_op(insn, ops[1]))
        elif m == "not":
            set_op(insn, ops[0], mk_not(get_op(insn, ops[0])))
        elif m == "and":
            set_op(insn, ops[0], mk_and(get_op(insn, ops[0]), get_op(insn, ops[1])))
        elif m == "or":
            set_op(insn, ops[0], mk_or(get_op(insn, ops[0]), get_op(insn, ops[1])))
        elif m == "xor":
            v1, v2 = get_op(insn, ops[0]), get_op(insn, ops[1])
            if v2 == ("CONST", 1):
                set_op(insn, ops[0], mk_not(v1))
            elif v1 == v2:
                set_op(insn, ops[0], ("CONST", 0))
            else:
                raise ValueError(f"Unexpected xor at {hex(insn.address)}")
        else:
            raise ValueError(f"Unexpected instruction {m}")

    return regs["rax"]


def to_cnf(node):
    op = node[0]
    if op == "VAR":
        return [[(node[1], True)]]
    if op == "NOT":
        inner = node[1]
        if inner[0] == "VAR":
            return [[(inner[1], False)]]
        if inner[0] == "AND":
            return to_cnf(("OR", mk_not(inner[1]), mk_not(inner[2])))
        if inner[0] == "OR":
            return to_cnf(mk_not(inner[1])) + to_cnf(mk_not(inner[2]))
        if inner[0] == "NOT":
            return to_cnf(inner[1])
    if op == "AND":
        return to_cnf(node[1]) + to_cnf(node[2])
    if op == "OR":
        c1, c2 = to_cnf(node[1]), to_cnf(node[2])
        return [a + b for a in c1 for b in c2]
    raise ValueError(f"Unexpected AST node: {node}")


def dpll(clauses, assign):
    changed = True
    while changed:
        changed = False
        new_clauses = []
        for cl in clauses:
            sat = False
            rem = []
            for lit in cl:
                v = abs(lit)
                if v in assign:
                    if (lit > 0) == assign[v]:
                        sat = True
                        break
                else:
                    rem.append(lit)
            if sat:
                continue
            if not rem:
                return None
            if len(rem) == 1:
                lit = rem[0]
                assign[abs(lit)] = lit > 0
                changed = True
            else:
                new_clauses.append(tuple(rem))
        clauses = new_clauses
        if not clauses:
            return assign

    var = abs(min(clauses, key=len)[0])
    for val in (True, False):
        a2 = assign.copy()
        a2[var] = val
        res = dpll(clauses, a2)
        if res is not None:
            return res
    return None


def main():
    with open(BINARY_PATH, "rb") as f:
        data = f.read()

    root = extract_ast(data)

    top_clauses = []
    work = [root]
    while work:
        node = work.pop()
        if node[0] == "AND":
            work.append(node[2])
            work.append(node[1])
        else:
            top_clauses.append(node)

    cnf = []
    for cl in top_clauses:
        cnf.extend(to_cnf(cl))
    cnf.append([(EXTRA_TRUE_IDX, True)])

    cnf_int = [tuple((v + 1) if pos else -(v + 1) for v, pos in cl) for cl in cnf]
    sol = dpll(cnf_int, {})
    if sol is None:
        raise RuntimeError("UNSAT")

    bits = ["0"] * BUF_LEN
    for v, val in sol.items():
        bits[v - 1] = "1" if val else "0"
    candidate = "".join(bits)

    indices = struct.unpack("<320i", data[FLAG_INDICES_ADDR:FLAG_INDICES_ADDR + 320 * 4])
    flag_bytes = bytearray(40)
    for i, idx in enumerate(indices):
        if bits[idx] == "1":
            flag_bytes[i >> 3] |= 1 << (i & 7)
    print("Recovered flag:", flag_bytes.decode("ascii"))

    res = subprocess.run(
        [BINARY_PATH],
        input=candidate + "\n",
        text=True,
        capture_output=True,
        check=True,
    )
    print(res.stdout.strip())


if __name__ == "__main__":
    main()
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`lactf{is_the_three_body_problem_np_hard}`

## Lecciones aprendidas

- Cuando una función verificadora compila miles de cláusulas lógicas sin saltos condicionales, la ejecución simbólica ligera sobre operaciones bit a bit (`mov`, `and`, `or`, `not`, `xor`) es mucho más rápida y limpia que usar emuladores o motores simbólicos pesados.
- Convertir el AST booleano directamente a CNF y aplicar un DPLL básico con propagación unitaria resuelve instancias de miles de cláusulas en milisegundos.
