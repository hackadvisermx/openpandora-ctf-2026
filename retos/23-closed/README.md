# 23 — closed

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 45  

## Objetivo

Inspeccionar el archivo `1D8CF3F1-0427-4ED2-86C0-E40A064D5345.png` para recuperar el mensaje oculto.

## Solución

Al leer los chunks del PNG, el chunk `tEXt` (`Description`) contiene directamente la flag:

```text
Closed for good. What the rock was keeping: HVM{d00r_w4s_n3v3r_l0ck3d}
```

## Resultado

`HVM{d00r_w4s_n3v3r_l0ck3d}`
