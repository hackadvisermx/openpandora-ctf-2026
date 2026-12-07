# 74 — helm hell

- **Categoría:** `rev`
- **Puntos:** `200`
- **ID CTFd:** `104`

## Objetivo

Analizar el *chart* de Helm en `helm-hell/templates/_helpers.tpl`, descompilar la máquina virtual ofuscada implementada mediante plantillas Go/Sprig y recuperar la entrada exacta de 40 caracteres que hace que el `ConfigMap` devuelva `"true"`.

## Análisis paso a paso

1. **Inspección del *chart* (`output.yaml` y `_helpers.tpl`):**
   `helm-hell/templates/output.yaml` renderiza un `ConfigMap` cuyo campo `data.result` invoca `{{- include "replicaHandler7951" . | quote }}`.
   En `helm-hell/templates/_helpers.tpl` (12,846 líneas, 232 bloques `define`), `replicaHandler7951` inicializa un diccionario de estado con:
   - `sea`: `(dict)` — cinta dispersa direccionable por índice entero (`0..255`).
   - `helm`: `0` — puntero de datos.
   - `cargo`: `""` — cadena de salida.
   - `provisions`: `(default "" .Values.input)` — entrada del usuario.
   - `logbook`: `0` — índice actual en la entrada.
   Luego llama a `volumeWorker7940` y devuelve `$mooringBay7952.cargo`.

2. **Identificación del compilador Brainfuck → Helm:**
   Cada bloque en `volumeWorker7940` y sus 223 plantillas alcanzables implementa una instrucción de **Brainfuck** rodeada de aritmética y condicionales muertos:
   - `>` / `<`: incrementa o decrementa `$helm` en 1.
   - `+` / `-`: actualiza `$sea[$helm]` módulo 256.
   - `,`: lee el siguiente byte de `$provisions` usando `$logbook`.
   - `.`: concatena un carácter en `$cargo`.
   - `[ ... ]`: un `define` recursivo de cola que comprueba `if ne $cell 0` y se vuelve a incluir a sí mismo.

3. **Descompilación e inversión de las restricciones:**
   Al descompilar `volumeWorker7940` obtenemos un programa Brainfuck de 2,286 caracteres con 41 instrucciones `,` y 9 `.`.
   El programa inicializa la celda 2 en `1` y ejecuta 40 bloques de verificación secuenciales de la forma:
   `>(+*a)[<(+*b)>-]<(+*c)>,<[->-<]>[>[-]<[-]]<`
   que calcula `esperado = a * b + c`, lee un byte de entrada, lo resta y pone la celda 2 en `0` si no coinciden. Un bloque 41 verifica que el byte 41 sea `0` (fin de cadena) y finalmente imprime `"true"` o `"false"`. Evaluando `chr(a * b + c)` para los 40 bloques recuperamos la bandera completa.

## Procedimiento reproducible

1. Guardar el siguiente script como `solve.py` en el directorio que contiene la carpeta `helm-hell/`:

```python
import re
from pathlib import Path


def parse_defines(tpl_path: Path) -> dict[str, list[tuple[int, str]]]:
    lines = tpl_path.read_text().splitlines()
    defines = {}
    cur_name = None
    depth = 0
    cur_lines = []
    for i, line in enumerate(lines, 1):
        tokens = re.findall(r"\{\{-\s*(.*?)\s*-\}\}", line)
        if cur_name is None:
            if tokens and tokens[0].startswith("define "):
                cur_name = tokens[0].split('"')[1]
                depth = 1
                cur_lines = []
            continue
        for t in tokens:
            if t.startswith("if "):
                depth += 1
            elif t == "end":
                depth -= 1
        if depth == 0:
            defines[cur_name] = cur_lines
            cur_name = None
        else:
            cur_lines.append((i, line.strip()))
    return defines


def eval_expr(expr: str, env: dict):
    expr = expr.strip()
    if expr.startswith("(") and expr.endswith(")"):
        d = 0
        ok = True
        for idx, ch in enumerate(expr):
            if ch == "(":
                d += 1
            elif ch == ")":
                d -= 1
            if d == 0 and idx < len(expr) - 1:
                ok = False
                break
        if ok:
            return eval_expr(expr[1:-1], env)
    if expr == "true":
        return True
    if expr == "false":
        return False
    if re.fullmatch(r"-?\d+", expr):
        return int(expr)
    if re.fullmatch(r"\$[a-zA-Z0-9_]+", expr):
        return env.get(expr, expr)

    parts = []
    cur = ""
    d = 0
    in_q = False
    for ch in expr:
        if ch == '"':
            in_q = not in_q
            cur += ch
        elif not in_q:
            if ch == "(":
                d += 1
                cur += ch
            elif ch == ")":
                d -= 1
                cur += ch
            elif ch == " " and d == 0:
                if cur:
                    parts.append(cur)
                    cur = ""
            else:
                cur += ch
        else:
            cur += ch
    if cur:
        parts.append(cur)

    op = parts[0]
    if op == "add":
        a, b = eval_expr(parts[1], env), eval_expr(parts[2], env)
        return a + b if isinstance(a, int) and isinstance(b, int) else ("add", a, b)
    if op == "sub":
        a, b = eval_expr(parts[1], env), eval_expr(parts[2], env)
        return a - b if isinstance(a, int) and isinstance(b, int) else ("sub", a, b)
    if op == "mul":
        a, b = eval_expr(parts[1], env), eval_expr(parts[2], env)
        return a * b if isinstance(a, int) and isinstance(b, int) else ("mul", a, b)
    if op == "ternary":
        t_val = eval_expr(parts[1], env)
        f_val = eval_expr(parts[2], env)
        cond = eval_expr(parts[3], env)
        return t_val if cond else f_val
    if op == "default":
        d_val = eval_expr(parts[1], env)
        v_val = eval_expr(parts[2], env)
        return v_val if isinstance(v_val, int) else ("default", d_val, v_val)
    if op == "mod":
        return ("mod", eval_expr(parts[1], env), eval_expr(parts[2], env))
    return expr


def simplify_helm_delta(ast) -> int:
    if ast == "$helm":
        return 0
    if isinstance(ast, tuple):
        op, a, b = ast
        if op == "add":
            if (a == "$helm" or isinstance(a, tuple)) and isinstance(b, int):
                return simplify_helm_delta(a) + b
            if (b == "$helm" or isinstance(b, tuple)) and isinstance(a, int):
                return simplify_helm_delta(b) + a
        if op == "sub":
            if (a == "$helm" or isinstance(a, tuple)) and isinstance(b, int):
                return simplify_helm_delta(a) - b
    raise ValueError(f"Cannot simplify helm expr: {ast}")


def simplify_cell_delta(ast) -> int:
    assert isinstance(ast, tuple) and ast[0] == "mod" and ast[2] == 256, ast

    def eval_c(x):
        if x == "CELL":
            return 0
        if isinstance(x, int):
            return x
        if isinstance(x, tuple):
            if x[0] == "add":
                return eval_c(x[1]) + eval_c(x[2])
            if x[0] == "sub":
                return eval_c(x[1]) - eval_c(x[2])
        raise ValueError(f"Unknown cell expr: {x}")

    return eval_c(ast[1]) % 256


def decompile_func(defines: dict, name: str) -> str:
    tokens = []
    for ln, s in defines[name]:
        for t in re.findall(r"\{\{-\s*(.*?)\s*-\}\}", s):
            tokens.append((ln, t))

    is_loop = any(f'include "{name}"' in t for _, t in tokens)
    bf = []
    env = {}
    idx = 0
    if is_loop:
        while idx < len(tokens):
            _, t = tokens[idx]
            idx += 1
            if t.startswith("if ne "):
                break
        end_idx = len(tokens) - 1
    else:
        end_idx = len(tokens)

    while idx < end_idx:
        ln, t = tokens[idx]
        if t.startswith("if lt $logbook (len $provisions)"):
            idx += 1
            while tokens[idx][1] != "end":
                idx += 1
            bf.append(",")
            idx += 1
            continue
        if t.startswith("if gt "):
            d = 1
            idx += 1
            while d > 0:
                if tokens[idx][1].startswith("if "):
                    d += 1
                elif tokens[idx][1] == "end":
                    d -= 1
                idx += 1
            continue
        if t.startswith("include "):
            callee = t.split('"')[1]
            if callee != name:
                bf.append("[" + decompile_func(defines, callee) + "]")
            idx += 1
            continue
        if "$cargo =" in t and "printf" in t:
            bf.append(".")
            idx += 1
            continue
        if "$helm =" in t and not t.endswith(".helm"):
            rhs = t.split("=", 1)[1].strip()
            delta = simplify_helm_delta(eval_expr(rhs, env))
            bf.append(">" if delta == 1 else "<")
            idx += 1
            continue
        if "set $sea " in t:
            m = re.match(r"\$_\s*:=\s*set\s+\$sea\s+(\$[a-zA-Z0-9_]+)\s+(.*)", t)
            d = simplify_cell_delta(eval_expr(m.group(2), env))
            bf.append("+" if d == 1 else "-")
            idx += 1
            continue
        m = re.match(r"(\$[a-zA-Z0-9_]+)\s*:?=\s*(.*)", t)
        if m:
            var, rhs = m.group(1), m.group(2).strip()
            if "index $sea " in rhs:
                env[var] = "CELL"
            elif var not in ("$sea", "$helm", "$cargo", "$provisions", "$logbook", "$_"):
                env[var] = eval_expr(rhs, env)
            idx += 1
            continue
        idx += 1
    return "".join(bf)


def run_bf(code: str, inp: str) -> str:
    tape = {}
    ptr = 0
    ip = 0
    in_idx = 0
    out = []
    stack = []
    jump = {}
    for i, c in enumerate(code):
        if c == "[":
            stack.append(i)
        elif c == "]":
            j = stack.pop()
            jump[i] = j
            jump[j] = i

    while ip < len(code):
        c = code[ip]
        if c == ">":
            ptr += 1
        elif c == "<":
            ptr -= 1
        elif c == "+":
            tape[ptr] = (tape.get(ptr, 0) + 1) % 256
        elif c == "-":
            tape[ptr] = (tape.get(ptr, 0) - 1) % 256
        elif c == ".":
            out.append(chr(tape.get(ptr, 0)))
        elif c == ",":
            if in_idx < len(inp):
                tape[ptr] = ord(inp[in_idx])
                in_idx += 1
        elif c == "[" and tape.get(ptr, 0) == 0:
            ip = jump[ip]
        elif c == "]" and tape.get(ptr, 0) != 0:
            ip = jump[ip]
        ip += 1
    return "".join(out)


def extract_flag(bf_code: str) -> str:
    pattern = re.compile(r">(\++)\[<(\++)>-\]<(\+*)>,<\[\->\-<\]>\[>\[-\]<\[-\]\]<")
    return "".join(chr(len(a) * len(b) + len(c)) for a, b, c in pattern.findall(bf_code))


if __name__ == "__main__":
    tpl = Path(__file__).parent / "helm-hell" / "templates" / "_helpers.tpl"
    defines = parse_defines(tpl)
    bf = decompile_func(defines, "volumeWorker7940")
    flag = extract_flag(bf)
    print(f"Recovered flag ({len(flag)} chars): {flag}")
    print(f"BF output on empty input: {run_bf(bf, '')!r}")
    print(f"BF output on flag:        {run_bf(bf, flag)!r}")
    print(f"BF output on flag+'x':    {run_bf(bf, flag + 'x')!r}")
```

2. Ejecutar:

```bash
python3 solve.py
```

## Resultado

`lactf{t4k1ng_7h3_h3lm_0f_h31m_73mp14t3s}`

## Lecciones aprendidas

- Incluso lenguajes de plantillas como Go/Helm pueden usarse para implementar máquinas virtuales Turing-completas; identificar las variables de estado (`tape`, `ptr`, `ip`, `input`, `output`) permite traducir el *template* a su representación intermedia original (Brainfuck).
- Al descompilar código ofuscado con expresiones muertas, evaluar parcialmente el AST con un entorno simbólico mínimo elimina el ruido aritmético y deja al descubierto la lógica exacta de verificación.
