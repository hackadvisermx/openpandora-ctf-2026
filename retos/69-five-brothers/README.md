# 69 — Five Brothers

**Categoría:** crypto  
**Puntos:** 200  
**ID CTFd:** 3  

## Objetivo

Descifrar el mensaje RSA enviado al cuarto hermano en `keys.txt`.

## Solución

Al calcular $\gcd(n_i, n_j)$ entre los 5 módulos RSA de `keys.txt`, `brother_2` y `brother_4` comparten un factor primo $p$. Dividiendo $n_4 / p = q$ se obtiene $\varphi(n_4) = (p-1)(q-1)$, la clave privada $d = e^{-1} \bmod \varphi(n_4)$ y la flag en claro.

## Resultado

`HVM{b0050dfcce8db36d73e52c08}`
