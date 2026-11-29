# Datos — LST Sevilla (Actividad 1)

## 1. Contenido de esta carpeta

- `raw/`: ficheros originales de USGS. **No se versionan** (5,9 GB en la descarga completa).
- `silver/`: salida limpia (CSV/Parquet/GeoTIFF). Se versiona solo si la licencia y el contenido lo permiten.
- `raw/raw_manifest.csv`: inventario del **raw seleccionado** (12 ficheros, sin transformar) con tamaño y SHA-256. **Sí se versiona**. No es silver: la salida limpia se genera después en `silver/`.
- `README.md`: este archivo: ficha de la fuente, cómo obtener la muestra y cómo generar la salida.

Las rutas se configuran con la variable de entorno `UHI_DATA_RAW`; por defecto se usa `data/raw/` relativa al repo. No se usan rutas absolutas de ningún ordenador.

## 2. Ficha de la fuente (5 apartados)

### Origen y acceso
- Proveedor: USGS/NASA, EarthExplorer (`https://earthexplorer.usgs.gov/`).
- Dataset: `Landsat 8-9 OLI/TIRS C2 L2` (ID `5e83d14f2fc39685`).
- Método: descarga manual documentada desde EarthExplorer; se obtuvieron las URLs firmadas de los ficheros concretos para evitar el *Product Bundle* completo (~959 MiB por escena).
- Requisitos: cuenta gratuita de USGS. Las URLs firmadas caducan y **no se versionan**.
- La descarga de los 6 ficheros de calidad (`QA_PIXEL` + `MTL`) la realiza Rafa de forma externa y se distribuye al equipo mediante el ZIP compartido que se indica abajo.

### Condiciones de uso
- Landsat Collection 2 es dato abierto de USGS/NASA (dominio público / *open data*). Verificar y enlazar aquí el texto oficial de condiciones antes de redistribuir.
- No asumir permisos solo por ser descargable. El raw completo no se publica; se comparten instrucciones y una muestra pequeña.

### Protección y privacidad
- La LST satelital no contiene datos personales.
- Credenciales y URLs firmadas quedan fuera del repo (`.env`, `*_urls.tsv`, ignorados).
- Se suben código, documentación, el manifiesto con hashes y muestras pequeñas permitidas.

### Frecuencia y cobertura
- Revisita: 16 días por satélite; ~8 días combinando Landsat 8 y 9.
- Resolución: 30 m entregada; térmica nativa ~100 m. Cobertura global.
- Periodo: junio–agosto de 2023, 2024 y 2025; AOI Sevilla (WRS-2 paths 201/202, row 034).
- Existe retraso entre adquisición y disponibilidad; la nubosidad reduce las escenas útiles.

### Granularidad y variables
- Un registro = un píxel de 30 m en una escena y fecha concretas; identificador `(scene_id, fila, col)`.
- CRS: EPSG:32630 (UTM 30N). GeoTIFF de 1 banda, `uint16`, compresión Deflate.

## 3. Muestra evaluable: 3 escenas × 4 capas = 12 ficheros

| Verano | Scene ID | Capas (4 por escena) |
|---|---|---|
| 2023 | `LC08_L2SP_201034_20230713_20230724_02_T1` | `_ST_B10.TIF`, `_ST_QA.TIF`, `_QA_PIXEL.TIF`, `_MTL.txt` |
| 2024 | `LC08_L2SP_201034_20240715_20240722_02_T1` | `_ST_B10.TIF`, `_ST_QA.TIF`, `_QA_PIXEL.TIF`, `_MTL.txt` |
| 2025 | `LC08_L2SP_201034_20250718_20250726_02_T1` | `_ST_B10.TIF`, `_ST_QA.TIF`, `_QA_PIXEL.TIF`, `_MTL.txt` |

Peso aproximado por escena: `ST_B10` ~87 MB, `ST_QA` ~25 MB, `QA_PIXEL` ~25 MB, `MTL` unos KB. Total ~400 MB, frente a los 5,9 GB de la descarga inicial.

Las 12 filas esperadas se listan en `raw/raw_manifest.csv`; las columnas `bytes` y `sha256` se rellenan cuando se dispone de los ficheros finales.

## 4. Cómo obtener los 12 ficheros

### Opción A — ZIP compartido (acordada por el equipo)
1. Descargar `lst_sevilla_3escenas.zip` desde `<PEGAR_ENLACE_DRIVE_UNIVERSIDAD>`.
2. Extraer los 12 ficheros directamente en `data/raw/` (o en la carpeta que indique `UHI_DATA_RAW`).
3. Completar/verificar `bytes` y `sha256` en `raw/raw_manifest.csv` (sección 5).

### Opción B — descarga manual desde EarthExplorer
Repetir la consulta: AOI polígono Sevilla, fechas 2023-06-01 a 2025-08-31, nubosidad 0–20 %, dataset `Landsat 8-9 OLI/TIRS C2 L2`, y descargar para cada `scene_id` las bandas `ST_B10`, `ST_QA`, `QA_PIXEL` y el fichero `MTL.txt`. Guardarlos con el nombre `<scene_id>_<banda>` en `data/raw/`.

> Las URLs firmadas de la descarga original se documentaron en el fichero local `landsat_sevilla_urls.tsv` (fuera del repo). Caducan, así que se regeneran desde EarthExplorer cuando haga falta.

## 5. Verificación de integridad

`raw/raw_manifest.csv` contiene `scene_id, banda, fichero, bytes, sha256`. Para comprobar un fichero:

```python
import hashlib
from pathlib import Path

p = Path("data/raw/NOMBRE_FICHERO.TIF")
print(hashlib.sha256(p.read_bytes()).hexdigest())
```

Si el hash no coincide con el manifest, volver a descargar ese fichero. Así los tres compañeros pueden demostrar que trabajan con exactamente los mismos bytes.

## 6. Variables y unidades

| Fichero | Variable | Conversión |
|---|---|---|
| `ST_B10.TIF` | LST en DN (`uint16`) | `K = DN * SCALE_FACTOR + ADD_OFFSET` (C2 L2: 0.00341802, 149.0); `°C = K - 273.15` |
| `ST_QA.TIF` | Incertidumbre de LST | `K = DN * 0.01` |
| `QA_PIXEL.TIF` | Máscara de bits | bit 0 fill, 1 oclusión, 2 saturación, 3 nube, 4 sombra, 7 agua |
| `MTL.txt` | Metadatos | escala/offset oficiales, fecha y hora de adquisición |

**LST es temperatura superficial diurna, no temperatura del aire.**

## 7. Dónde está la salida y cómo generarla

```bash
python -m src.pipeline
```

Genera en `data/silver/`: `lst_sevilla_muestra.csv` (principal), `lst_sevilla_muestra.parquet` (opcional) y `lst_<fecha>_clean.tif` por escena. La tabla tiene una fila por píxel; el GeoTIFF es la vista espacial derivada con `nodata = -9999`.

## 8. Qué NO se sube a GitHub y por qué

- `data/raw/*`: decenas de GB en la descarga completa; se mantiene en local.
- `*_urls.tsv`: URLs firmadas caducadas y posibles tokens.
- `.env` y credenciales: secretos.
- Temporales (`*.tmp`, `*.bak`).

## 9. Limitaciones

LST superficial ≠ temperatura del aire; solo observaciones diurnas (~10:30–11:30 local); revisita limitada y nubosidad; resolución térmica efectiva ~100 m; solo 3 veranos y una ciudad.
