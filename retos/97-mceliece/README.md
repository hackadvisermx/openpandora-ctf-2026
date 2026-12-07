# 97 — McEliece

- **Categoría:** `crypto`
- **Puntos:** `500`
- **ID CTFd:** `169`

## Objetivo

Romper la variante de McEliece basada en un código Generalized Reed–Solomon (GRS) sobre $\mathbb{F}_{521}$ ampliado con 39 columnas aleatorias (`params.sobj`, `pubkey.sobj`, `flag_enc.sobj`), distinguir las 256 columnas GRS, recuperar los parámetros secretos $(\alpha, v)$ y decodificar el vector de error para obtener la bandera.

## Análisis paso a paso

1. **Estructura de la clave pública (`chall.sage`):**
   Con $p = 521$, $n = 256$, $k = 169$ y $r = 39$ ($N = n + r = 295$), la matriz generadora pública es:
   $$G_{\text{pub}} = S^{-1} [G_{\text{GRS}} \mid R] Q^{-1}$$
   donde $S \in GL_{169}(\mathbb{F}_{521})$, $R$ es aleatoria de tamaño $169 \times 39$ y $Q$ es una permutación de las $295$ columnas. El cifrado añade un vector de error $e$ de peso $\lfloor (N - k)/4 \rfloor = 31$.

2. **Distinción de las $n = 256$ columnas GRS (producto de Schur sobre código acortado):**
   El cuadrado de Schur directo $C_{\text{pub}}^{\star 2}$ llena todo $\mathbb{F}_{521}^{295}$ porque $2k - 1 = 337 > 256$. Acortando $C_{\text{pub}}$ en un subconjunto aleatorio $I$ de tamaño $s = 125$ (subcódigo nulo en $I$ y luego perforado en $I$), la dimensión baja a $k - s = 44$ sobre longitud $170$. Sobre las coordenadas GRS restantes, el cuadrado de Schur tiene dimensión menor que su longitud, dejando un espacio dual $(C_{\text{short}}^{\star 2})^\perp$ no trivial cuyo soporte está contenido estrictamente en las coordenadas GRS. Repitiendo en varios subconjuntos aleatorios se identifican las $256$ columnas GRS.

3. **Ataque de Sidelnikov–Shestakov:**
   Restringiendo $G_{\text{pub}}$ a las 256 columnas GRS y reduciendo a forma sistemática $[I_{169} \mid A]$, las razones cruzadas entre entradas de $A$ cancelan los multiplicadores de fila y columna, revelando relaciones invariantes de Möbius entre los puntos de evaluación $\alpha_j$. Fijando $\alpha_{P[0]} = 0$, $\alpha_{P[1]} = 1$ y probando $\alpha_{F[0]} = t \in \mathbb{F}_{521} \setminus \{0, 1\}$, se determinan todos los $\alpha_j$ y los multiplicadores $v_j$ (verificando $G_{\text{GRS}} H_{\text{GRS}}^T = 0$).

4. **Decodificación Berlekamp–Welch:**
   Restringiendo `flag_enc` a las 256 columnas GRS, el peso del error cae a $25 \le \lfloor (256 - 169)/2 \rfloor = 43$. Resolviendo el sistema lineal de Berlekamp–Welch $Q(\alpha_x) = (y_x / v_x) E(\alpha_x)$ sobre $\mathbb{F}_{521}$ se recupera $m$, y eliminando el relleno final en base 521 se obtiene la bandera.

## Procedimiento reproducible

El *script* completo en Python puro (incluye un *unpickler* mínimo para leer `.sobj` sin necesidad de SageMath) se encuentra en [solve.py](file:///Users/castr/tmp/sec-ctfs/ctf-writeups/openpandora-ctf-2026/retos/97-mceliece/solve.py). Para ejecutarlo desde la carpeta donde están `pubkey.sobj` y `flag_enc.sobj`:

```bash
python3 solve.py
```

Salida observada:
```text
[*] Loaded pubkey (169x295) and flag_enc (1x295)
[+] Identified 256 GRS columns
[+] Recovered GRS evaluation points and multipliers via Sidelnikov-Shestakov
[+] Decoded GRS codeword (errors on GRS part: 25)
[+] FLAG: HVM{ebba5e5ac53cf2b2649c83bd}
```

## Resultado

`HVM{ebba5e5ac53cf2b2649c83bd}`

## Lecciones aprendidas

- Añadir columnas aleatorias a un código GRS en McEliece no oculta su estructura algebraica frente al producto de Schur sobre códigos acortados (*shortened Schur square distinguisher*).
- Una vez aisladas las columnas GRS, el ataque clásico de Sidelnikov–Shestakov recupera la clave privada en segundos.
