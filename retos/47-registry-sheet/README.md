# 47 — Registry Sheet

**Categoría:** forensics  
**Puntos:** 100  
**ID CTFd:** 92  

## Objetivo

Localizar y reconstruir la información oculta dentro del libro de cálculo `court_service_registry.xlsx`.

## Análisis paso a paso

1. **Estructura interna de un archivo `.xlsx`:** El formato Office Open XML (`.xlsx`) es un archivo ZIP que contiene documentos XML. Al descomprimir `court_service_registry.xlsx`, el archivo `xl/workbook.xml` enumera las hojas del libro y su estado de visibilidad.
2. **Detección de una hoja `veryHidden`:** En `xl/workbook.xml` figuran dos hojas:
   - `Registry` (`sheetId="1"`, `state="visible"`, `r:id="rId1"`).
   - `vale_basement` (`sheetId="2"`, `state="veryHidden"`, `r:id="rId2"`).
   En Excel, el atributo `state="veryHidden"` impide que la hoja aparezca en el menú estándar de "Mostrar hojas" de la interfaz gráfica, por lo que solo es visible inspeccionando el XML o mediante macros/herramientas forenses.
3. **Extracción y reordenamiento de los fragmentos:** La hoja oculta corresponde a `xl/worksheets/sheet2.xml`. Su tabla (`A1:B8`) contiene las columnas `piece` y `order`, con 7 fragmentos desordenados (`order` de `0` a `6`):
   - `0`: `HVM{v`
   - `1`: `4l3s_`
   - `2`: `r3g1s`
   - `3`: `try_h`
   - `4`: `4s_4_`
   - `5`: `b4s3m`
   - `6`: `3nt}`
   Concatenando `piece` en orden ascendente de `order` se obtiene la flag completa.

## Procedimiento reproducible

Inspección manual con `unzip` y reconstrucción automática en Python usando únicamente la biblioteca estándar:

```bash
unzip -l court_service_registry.xlsx
unzip -p court_service_registry.xlsx xl/workbook.xml
```

```python
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

with zipfile.ZipFile("court_service_registry.xlsx") as zf:
    workbook = ET.fromstring(zf.read("xl/workbook.xml"))
    for sheet in workbook.findall(".//m:sheet", NS):
        print(sheet.attrib.get("name"), sheet.attrib.get("state"))

    sheet2 = ET.fromstring(zf.read("xl/worksheets/sheet2.xml"))
    fragments = []
    for row in sheet2.findall(".//m:row", NS)[1:]:  # omitir cabecera (piece, order)
        cells = row.findall("m:c", NS)
        piece = cells[0].find("m:is/m:t", NS).text
        order = int(cells[1].find("m:v", NS).text)
        fragments.append((order, piece))

flag = "".join(piece for _, piece in sorted(fragments))
print("Flag:", flag)
```

## Resultado

`HVM{v4l3s_r3g1stry_h4s_4_b4s3m3nt}`

## Lecciones aprendidas

- Los documentos Office modernos (`.xlsx`, `.docx`, `.pptx`) son contenedores ZIP con estructura XML abierta; la inspección directa del XML revela metadatos y contenido oculto que la interfaz de usuario no muestra.
- El estado `veryHidden` en hojas de cálculo constituye únicamente ocultación visual, no un mecanismo de confidencialidad ni control de acceso.
