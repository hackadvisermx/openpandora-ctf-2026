# 58 — very-hot

**Categoría:** crypto  
**Puntos:** 150  
**ID CTFd:** 20  

## Objetivo

Recuperar el mensaje cifrado con RSA multiprimo en `src.py` y `out.txt`.

## Solución

El módulo es $n = p(p+6)(p+12)$, por lo que $p \approx \lfloor n^{1/3} \rfloor$. Mediante búsqueda binaria alrededor de $n^{1/3}$ se halla $p$, se calcula $\varphi(n) = (p-1)(p+5)(p+11)$ y se descifra `ct`.

## Resultado

`HVM{t00_h0t_t0_h4ndl3_tw1c3}`
