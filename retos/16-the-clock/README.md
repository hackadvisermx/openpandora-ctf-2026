# 16 — the-clock

**Categoría:** crypto  
**Puntos:** 100  
**ID CTFd:** 33  

## Objetivo

Recuperar el secreto compartido en el grupo del reloj $x^2 + y^2 \equiv 1 \pmod p$ y descifrar la flag AES-ECB.

## Solución

1. Se recupera el primo $p$ mediante $\gcd(x_G^2 + y_G^2 - 1, x_A^2 + y_A^2 - 1, x_B^2 + y_B^2 - 1)$.
2. Como $p \equiv 3 \pmod 4$, el orden del grupo es $p + 1$, el cual factoriza completamente en primos pequeños de hasta 16 bits ($\le 64489$).
3. Con Pohlig-Hellman + BSGS se obtiene `alice_secret`, se calcula el secreto compartido y se descifra el bloque AES-128-ECB.

## Resultado

`lactf{t1m3_c0m3s_f4r_u_4all}`
