# 27 — mixed signals

**Categoría:** misc  
**Puntos:** 100  
**ID CTFd:** 50  

## Objetivo

Recuperar la flag contenida en el archivo de audio `message.wav`.

## Análisis paso a paso

1. **Inspección técnica de `message.wav`:**
   Al analizar la cabecera WAV con Python (`wave`), se trata de un archivo de audio PCM sin comprimir:
   - Canales: 1 (mono)
   - Profundidad de muestra: 16 bits (`sampwidth = 2` bytes)
   - Frecuencia de muestreo: `48000` Hz
   - Duración: `33.45` segundos (`1605632` muestras)

2. **Análisis auditivo y transcripción:**
   Al reproducir `message.wav` (siguiendo la indicación del enunciado de que la flag es directamente audible), se escucha una locución clara que dicta la flag carácter por carácter utilizando el **alfabeto fonético de la OTAN** y nombres explícitos para los símbolos (`Open Brace`, `Underscore`, `End Brace`):

   > *Lima Alpha Charlie Tango Foxtrot Open Brace Charlie Four November Underscore Yankee Zero Uniform Underscore Papa Lima Zulu Underscore Uniform November Mike One X-ray Underscore Mike Yankee Underscore Sierra One Golf November Four Lima Zulu End Brace*

3. **Conversión a texto:**
   Traduciendo cada palabra fonética a su carácter correspondiente:
   - `Lima Alpha Charlie Tango Foxtrot` $\rightarrow$ `lactf`
   - `Open Brace` $\rightarrow$ `{`
   - `Charlie Four November` $\rightarrow$ `c4n`
   - `Underscore` $\rightarrow$ `_`
   - `Yankee Zero Uniform` $\rightarrow$ `y0u`
   - `Underscore` $\rightarrow$ `_`
   - `Papa Lima Zulu` $\rightarrow$ `plz`
   - `Underscore` $\rightarrow$ `_`
   - `Uniform November Mike One X-ray` $\rightarrow$ `unm1x`
   - `Underscore` $\rightarrow$ `_`
   - `Mike Yankee` $\rightarrow$ `my`
   - `Underscore` $\rightarrow$ `_`
   - `Sierra One Golf November Four Lima Zulu` $\rightarrow$ `s1gn4lz`
   - `End Brace` $\rightarrow$ `}`

## Procedimiento reproducible

1. Verificar los parámetros del archivo WAV y reproducirlo:

```bash
python3 -c '
import wave
with wave.open("message.wav", "rb") as w:
    print(w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes())
'
afplay message.wav   # macOS (o aplay/ffplay en Linux)
```

2. Script de verificación para mapear la transcripción del alfabeto fonético OTAN a la flag final:

```python
nato = {
    "Alpha": "a", "Bravo": "b", "Charlie": "c", "Delta": "d", "Echo": "e",
    "Foxtrot": "f", "Golf": "g", "Hotel": "h", "India": "i", "Juliett": "j",
    "Kilo": "k", "Lima": "l", "Mike": "m", "November": "n", "Oscar": "o",
    "Papa": "p", "Quebec": "q", "Romeo": "r", "Sierra": "s", "Tango": "t",
    "Uniform": "u", "Victor": "v", "Whiskey": "w", "X-ray": "x", "Yankee": "y",
    "Zulu": "z", "Zero": "0", "One": "1", "Two": "2", "Three": "3",
    "Four": "4", "Five": "5", "Six": "6", "Seven": "7", "Eight": "8", "Nine": "9",
    "Open Brace": "{", "End Brace": "}", "Underscore": "_",
}

tokens = [
    "Lima", "Alpha", "Charlie", "Tango", "Foxtrot", "Open Brace",
    "Charlie", "Four", "November", "Underscore",
    "Yankee", "Zero", "Uniform", "Underscore",
    "Papa", "Lima", "Zulu", "Underscore",
    "Uniform", "November", "Mike", "One", "X-ray", "Underscore",
    "Mike", "Yankee", "Underscore",
    "Sierra", "One", "Golf", "November", "Four", "Lima", "Zulu",
    "End Brace",
]

print("".join(nato[t] for t in tokens))
```

## Resultado

`lactf{c4n_y0u_plz_unm1x_my_s1gn4lz}`

## Lecciones aprendidas

- Antes de aplicar análisis espectral o extracción LSB en un reto de audio, conviene escuchar la pista completa y verificar sus parámetros básicos (`wave`).
- El conocimiento del alfabeto fonético OTAN permite transcribir sin ambigüedad caracteres alfanuméricos similares (como `1`/`l` o `0`/`o`).
