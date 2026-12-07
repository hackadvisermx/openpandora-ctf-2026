# 25 — gacha

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 48  

## Objetivo

Recuperar la flag dibujada sobre `uwu.png` en `chall.zip`.

## Solución

Según `package.sh`, `owo.png` y `uwu.png` tienen las mismas dimensiones (`1920x1080`, RGB) y se cifraron con ImageMagick `-encipher` usando la misma `secret.key`. Al aplicar XOR píxel a píxel entre `owo.png` y `uwu.png` se cancela el flujo de clave y queda legible el texto rojo dibujado en la fila `y=540`.

## Resultado

`lactf{zh0ng_l7_x_ch7ld3_b4t_w7th_x0r}`
