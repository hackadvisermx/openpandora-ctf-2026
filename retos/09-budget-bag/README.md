# 09 — budget-bag

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 26  

## Objetivo

Recuperar `flag` a partir de la suma ponderada de puntos sobre una curva elíptica desconocida `DollarStore()`.

## Análisis

Con dos puntos dados $(x_1, y_1)$ y $(x_2, y_2)$ se recuperan los parámetros de Weierstrass:

$$a = \frac{y_1^2 - y_2^2 - (x_1^3 - x_2^3)}{x_1 - x_2} \bmod p = 0, \qquad b = y_1^2 - x_1^3 - a x_1 \bmod p = 0$$

La curva es singular (cúspide $y^2 \equiv x^3 \pmod p$). El mapeo $(x, y) \mapsto x/y \bmod p$ es un isomorfismo al grupo aditivo $(\mathbb{F}_p, +)$, reduciendo la suma de puntos a una ecuación lineal modular:

$$\sum_{i=0}^{16} c_i u_i \equiv u_s \pmod p$$

donde cada $c_i < 1024$ (10 bits).

## Solución

Se construye la matriz de retículo correspondiente y se aplica reducción LLL (usando precisión `Decimal` de 120 dígitos) para recuperar el vector corto $(c_0, \dots, c_{16})$ y extraer `c_i & 0xff` como caracteres ASCII.

## Resultado

`lactf{im_w4y_t00_br0k3!}`
