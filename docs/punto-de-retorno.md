# Punto de retorno — OpenPandora CTF 2026

- **Fecha:** 2026-12-06 22:20 (CST)
- **Repositorio:** `hackadvisermx/openpandora-ctf-2026` (rama `main`, último commit previo: `84cfb51`)
- **Plataforma:** `https://ctf.openpandora.tech/challenges` (*Human vs Machine 01*)

## Estado general en CTFd

- **Retos resueltos y verificados:** `88 / 151` (**`13,950` puntos**)
- **Retos documentados en `retos/`:** `01`–`93` (excluyendo `15`, `26`, `29`, `44`, `61` que no se completaron o fueron omitidos)
- **Pendientes totales (`63`):**
  - `forensics`: **0** (100 % completada)
  - `rev`: **1**
  - `crypto`: **5**
  - `misc`: **6**
  - `web`: **17**
  - `pwn`: **34**

## Siguientes retos recomendados (`crypto` / `rev` / `misc`, 12 pendientes)

| ID CTFd | Nombre | Categoría | Puntos | Notas |
|---:|---|---|---:|---|
| 32 | `spreading-secrets` | `crypto` | 100 | Pendiente de tandas anteriores |
| 35 | `mikumikubeam` | `misc` | 150 | Pendiente de tandas anteriores |
| 126 | `JSFudge` | `misc` | 300 | Evaluador JS restringido (`nc 18122`) |
| 135 | `H8 Teaser` | `misc` | 300 | Descargado en `tmp/93-h8-teaser/` (`nc 18132`) |
| 140 | `Py Storage` | `misc` | 300 | Descargado en `tmp/87-py-storage/` (`nc 18136`) |
| 141 | `MyTLS` | `crypto` | 300 | Descargado en `tmp/88-mytls/` (`nc 18137`) |
| 152 | `Pycjail` | `misc` | 300 | Pendiente |
| 116 | `Blinders` | `crypto` | 500 | Firma ciega RSA (`nc 18110`) |
| 117 | `Cursved` | `crypto` | 500 | Curvas / criptografía |
| 167 | `Vector's Machine` | `misc` | 500 | Pendiente |
| 168 | `im-pio-ssible` | `rev` | 500 | Último reto pendiente de `rev` |
| 169 | `McEliece` | `crypto` | 500 | Criptosistema basado en códigos |

## Convenciones activas para retomar

1. **Estándar de write-ups (`README.md`):**
   - Cada reto nuevo se documenta en `retos/NN-slug/README.md` (continuando en `94-...`) en español con las 6 secciones obligatorias: metadatos (`Categoría`, `Puntos`, `ID CTFd`), `## Objetivo`, `## Análisis paso a paso`, `## Procedimiento reproducible` (comandos exactos y script completo ejecutable), `## Resultado` y `## Lecciones aprendidas`.
   - Actualizar la tabla e historial en `docs/retos.md` y respaldar con `git commit` + `git push`.
2. **Protocolo anti-baneo (`docs/anti-baneo.md`):**
   - Verificar `visible_in_ui` antes de interactuar o enviar banderas.
   - Enviar banderas mediante `fetch('/api/v1/challenges/attempt')` en la pestaña autenticada de Playwright sin robar foco ni hacer *bursts* agresivos.
3. **Entorno local disponible:**
   - Contenedor Docker `pwn-local` (`ubuntu:22.04`) activo para análisis de binarios ELF x86-64.
   - Archivos temporales y *handouts* descargados permanecen en `tmp/` (excluido por `.gitignore`).
