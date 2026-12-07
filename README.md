# OpenPandora CTF 2026 — Write-ups (`Human vs Machine 01`)

Repositorio de soluciones didácticas y reproducibles de [OpenPandora CTF 2026 — Human vs Machine 01](https://ctf.openpandora.tech/challenges), elaborado por el equipo **hackuaz** (`hackadvisermx`).

## Resumen del evento

- **Evento:** OpenPandora CTF 2026 (`Human vs Machine 01`)
- **Equipo:** `hackuaz` (`hackadvisermx`)
- **Marcador final en CTFd:** **48th place** — **18,300 puntos**
- **Write-ups documentados:** **95 directorios** en `retos/` (numerados hasta `100`, con **97 retos** registrados en [docs/retos.md](docs/retos.md) sumando **16,400 puntos** documentados)

| Categoría | Retos en índice | Enfoque principal |
| :--- | :---: | :--- |
| `crypto` | 29 | RSA, curvas elípticas, códigos GRS/McEliece, PRNG, CRT, álgebra sobre $\mathbb{F}_p$ |
| `rev` | 29 | Binarios x86-64/ARM/WASM/Java, máquinas virtuales, Z3/SMT, análisis estático |
| `misc` | 27 | Esteganografía, autómatas, protocolos de red, programación dinámica y optimización |
| `forensics` | 9 | Bitácoras, capturas, registro de sistema, artefactos en disco y audio |
| `web` | 3 | Lógica de aplicación, autenticación y configuración |

## Estructura del repositorio

```text
openpandora-ctf-2026/
├── README.md          # Presentación y guía de uso para estudiantes
├── docs/
│   ├── retos.md       # Inventario completo y bitácora de resolución
│   └── ...
└── retos/
    └── NN-slug/
        ├── README.md  # Write-up paso a paso + script reproducible
        └── ...        # Scripts auxiliares cuando el solver es extenso
```

## Estándar didáctico de cada write-up

Todos los write-ups en `retos/NN-slug/README.md` están redactados en español pensando en estudiantes que quieran aprender y reproducir cada solución desde cero:

1. **Metadatos:** categoría, puntaje e ID en CTFd.
2. **Objetivo:** qué artefacto o servicio se analiza y qué se busca obtener.
3. **Análisis paso a paso:** explicación clara del fundamento técnico, criptográfico o de ingeniería inversa.
4. **Procedimiento reproducible:** comandos exactos y *script* completo (`Python`, `Node`, `PARI/GP` o `Bash`).
5. **Resultado:** la bandera verificada.
6. **Lecciones aprendidas:** síntesis de la vulnerabilidad o técnica y cómo prevenirla o aplicarla.

## Cómo reproducir las soluciones

La mayoría de los *scripts* requieren únicamente Python 3 estándar. Para los retos con dependencias específicas se indica el comando exacto en cada write-up (por ejemplo, `uv run --with pycryptodome,z3-solver,ecdsa python3 solve.py` o `gp` de PARI/GP).

## Índice de retos

Consulta el listado completo con categorías, puntajes y enlaces en [docs/retos.md](docs/retos.md).

> Las credenciales, *cookies*, *tokens* y archivos temporales locales se mantienen fuera del repositorio mediante `.gitignore`.
