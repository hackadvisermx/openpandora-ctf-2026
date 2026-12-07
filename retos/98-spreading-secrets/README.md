# 98 — spreading-secrets

- **Categoría:** `crypto`
- **Puntos:** `100`
- **ID CTFd:** `32`

## Objetivo

Recuperar la bandera $s$ a partir de una única compartición $(1, y_1)$ generada con el esquema de `chall.py`, donde todos los coeficientes del polinomio de Shamir se derivan determinísticamente del propio secreto mediante un generador cúbico módulo un primo $p$ de 512 bits.

## Análisis paso a paso

1. **Estructura determinista del polinomio:**
   En `chall.py`, el secreto $s = \text{bytes\_to\_long}(\text{FLAG})$ es el término independiente de un polinomio de grado $t - 1 = 9$ sobre $\mathbb{F}_p$:
   $$Q(x) = \sum_{i=0}^{9} c_i x^i \pmod{p}, \quad c_0 = s$$
   En lugar de elegir $c_1, \dots, c_9$ al azar, el programa calcula:
   $$c_i = f^{(i)}(s) \pmod{p}, \quad f(z) = a z^3 + b z^2 + c z + d \pmod{p}$$

2. **Reducción a una ecuación polinómica univariada:**
   Conociendo $\text{Share}_1 = (1, y_1)$, evaluar $Q(1)$ produce:
   $$y_1 \equiv \sum_{i=0}^{9} f^{(i)}(s) \pmod{p}$$
   Tratando a $s$ como indeterminada sobre $\mathbb{F}_p$, la expresión $P(s) = \left(\sum_{i=0}^{9} f^{(i)}(s)\right) - y_1 \in \mathbb{F}_p[s]$ es un polinomio conocido de grado $3^9 = 19683$.

3. **Búsqueda de raíces en $\mathbb{F}_p$:**
   Usando `polrootsmod(P, p)` en PARI/GP (algoritmo de Cantor–Zassenhaus sobre $\gcd(P(s), s^p - s)$), se obtienen dos raíces en $\mathbb{F}_p$; al convertir la primera a *bytes* en *big-endian* aparece la bandera legible en ASCII.

## Procedimiento reproducible

1. Guardar y ejecutar `solve.py` (requiere PARI/GP `gp` instalado):

```python
#!/usr/bin/env python3
import re
import shutil
import subprocess

P = 12670098302188507742440574100120556372985016944156009521523684257469947870807586552014769435979834701674318132454810503226645543995288281801918123674138911
A = 4378187236568178488156374902954033554168817612809876836185687985356955098509507459200406211027348332345207938363733672019865513005277165462577884966531159
B = 5998166089683146776473147900393246465728273146407202321254637450343601143170006002385750343013383427197663710513197549189847700541599566914287390375415919
C = 4686793799228153029935979752698557491405526130735717565192889910432631294797555886472384740255952748527852713105925980690986384345817550367242929172758571
D = 4434206240071905077800829033789797199713643458206586525895301388157719638163994101476076768832337473337639479654350629169805328840025579672685071683035027
Y1 = 6435837956013280115905597517488571345655611296436677708042037032302040770233786701092776352064370211838708484430835996068916818951183247574887417224511655
THRESHOLD = 10


def solve_with_pari() -> list[int]:
    gp_path = shutil.which("gp")
    assert gp_path is not None, "PARI/GP ('gp') requerido"
    gp_script = f"""
p = {P};
a = Mod({A}, p); b = Mod({B}, p); c = Mod({C}, p); d = Mod({D}, p);
y1 = Mod({Y1}, p);
s = Mod(1, p) * x;
P = s;
for(i=1, {THRESHOLD - 1}, s = a*s^3 + b*s^2 + c*s + d; P += s);
P -= y1;
print(lift(polrootsmod(P, p)));
"""
    proc = subprocess.run([gp_path, "-q", "-s", "512M"], input=gp_script, text=True, capture_output=True, check=True)
    return [int(n) for n in re.findall(r"\d+", proc.stdout)]


for root in solve_with_pari():
    raw = root.to_bytes((root.bit_length() + 7) // 8, "big")
    try:
        print(raw.decode("ascii"))
    except UnicodeDecodeError:
        pass
```

```bash
python3 solve.py
```

## Resultado

`lactf{d0nt_d3r1v3_th3_wh0l3_p0lyn0m14l_fr0m_th3_s3cr3t_t00!!!}`

## Lecciones aprendidas

- En *Shamir's Secret Sharing*, la seguridad teórica exige que cada coeficiente $c_1, \dots, c_{t-1}$ sea uniforme e independiente del secreto $c_0$.
- Derivar coeficientes mediante un PRNG algebraico convierte un sistema indeterminado en una ecuación polinómica resoluble con una sola compartición.
