# OpenPandora CTF 2026 — write-ups

Resolución y documentación de los retos de [OpenPandora CTF 2026](https://ctf.openpandora.tech/challenges).

## Estado

- Repositorio local independiente, creado dentro de `ctf-writeups/`.
- Fecha de inicio: 2026-12-06.
- El acceso a los retos y el envío de flags requieren sesión en `ctf.openpandora.tech`.

## Estructura

```text
retos/NN-slug/
  README.md       # análisis, solución y flag (sin publicar secretos por accidente)
docs/
  retos.md        # inventario y seguimiento
```

## Criterios de documentación

Cada write-up en `retos/NN-slug/README.md` debe seguir un formato **didáctico, paso a paso y 100 % reproducible** pensado para estudiantes:

1. **Metadatos**: Categoría, Puntos, ID CTFd.
2. **Objetivo**: qué archivo o servicio se entrega y qué se busca recuperar.
3. **Análisis paso a paso**: explicación clara de los conceptos técnicos, pistas o propiedades matemáticas/de ingeniería inversa utilizadas.
4. **Procedimiento reproducible**: comandos exactos de terminal y script completo (Python / Node / Bash) listo para copiar y ejecutar sobre los archivos del reto.
5. **Resultado**: la flag verificada.
6. **Lecciones aprendidas**: aprendizajes clave para estudiantes.

Las credenciales, cookies y tokens se mantienen fuera del repositorio.

## Referencias

- [OpenPandora CTF — Retos](https://ctf.openpandora.tech/challenges)
