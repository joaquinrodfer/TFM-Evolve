# Datos — LST Sevilla (Actividad 1)

## 1. Contenido de esta carpeta

- `raw/`: ficheros originales de USGS, en `raw/<scene_id>/` (sin subcarpeta `landsat/`) que no se suben.
- `silver/`: salida limpia versionada (CSV principal, GeoTIFF limpio por escena y GeoJSON del AOI). El Parquet es opcional y no se incluye.
- `raw/raw_manifest.csv`: inventario del **raw seleccionado** (12 ficheros, sin transformar) con tamaño y SHA-256. **Sí se versiona**. No es silver: la salida limpia se genera después en `silver/`.
- `README.md`: este archivo: ficha de la fuente, cómo obtener la muestra y cómo generar la salida.

Las rutas se configuran con la variable de entorno `UHI_DATA_RAW`; por defecto se usa `data/raw/` relativa al repo. No se usan rutas absolutas de ningún ordenador.

## 2. Ficha de la fuente (5 apartados)

### Origen y acceso
- Proveedor: USGS/NASA, EarthExplorer (`https://earthexplorer.usgs.gov/`).
- Dataset: `Landsat 8-9 OLI/TIRS C2 L2` (ID `5e83d14f2fc39685`).
- Método: descarga manual desde EarthExplorer, eligiendo ficheros sueltos con **Select Files** para evitar el *Product Bundle* completo. Fecha de acceso: 01/12/2026.
- Formato: GeoTIFF (bandas) y texto (`MTL.txt`).
- Requisitos: cuenta gratuita de USGS.
- DOI del producto (según el `MTL`): `https://doi.org/10.5066/P9OGBGM6`.

### Condiciones de uso
- **Dato de dominio público (USGS/NASA).** USGS declara que sus datos producidos son de dominio público y la página oficial de Landsat Collection 2 indica que **no hay restricciones de uso** de los productos Landsat. Verificado en <https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits> y <https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products>.
- Se pide (no obligatorio) citar el producto: Earth Resources Observation and Science (EROS) Center. (2020). *Landsat 8-9 Operational Land Imager / Thermal Infrared Sensor Level-2, Collection 2* [dataset]. U.S. Geological Survey. <https://doi.org/10.5066/P9OGBGM6>.
- El raw completo no se publica en el repo; se comparten instrucciones y una muestra pequeña, y el acceso al ZIP de Drive es solo para los integrantes del proyecto.

### Protección y privacidad
- La LST satelital no contiene datos personales.
- Credenciales y URLs firmadas quedan fuera del repo (`.env`, `*_urls.tsv`, ignorados).
- Se suben código, documentación, el manifiesto con hashes y muestras pequeñas permitidas.

### Frecuencia y cobertura
- Revisita: 16 días por satélite; ~8 días combinando Landsat 8 y 9.
- Resolución: 30 m entregada por remuestreo/interpolación de USGS en C2 L2; térmica nativa ~100 m (TIRS). Cobertura global.
- Muestra obtenida: 4 de julio de 2023, 22 de julio de 2024 y 9 de julio de 2025 (no cubre veranos completos). AOI Sevilla, WRS-2 path 202, row 034.
- El path 201, row 034 se descartó: Sevilla cae en su zona sin datos (DN = 0).
- Existe retraso entre adquisición y disponibilidad; la nubosidad reduce las escenas útiles.

### Granularidad y variables
- Un registro = un píxel de la rejilla entregada de 30 m en una escena y fecha concretas (resolución térmica efectiva ~100 m, remuestreada a 30 m por USGS); identificador `(scene_id, fila, col)`.
- CRS: EPSG:32629 (UTM 29N), leído de los ráster.
- GeoTIFF de 1 banda: `ST_B10` y `QA_PIXEL` en `uint16`; `ST_QA` en `int16`, con sin dato = -9999. En `ST_B10`, sin dato = 0.

## 3. Muestra evaluable: 3 escenas × 4 capas = 12 ficheros

| Verano | Scene ID | Capas (4 por escena) |
|---|---|---|
| 2023 (04/07) | `LC08_L2SP_202034_20230704_20230717_02_T1` | `_ST_B10.TIF`, `_ST_QA.TIF`, `_QA_PIXEL.TIF`, `_MTL.txt` |
| 2024 (22/07) | `LC08_L2SP_202034_20240722_20240731_02_T1` | `_ST_B10.TIF`, `_ST_QA.TIF`, `_QA_PIXEL.TIF`, `_MTL.txt` |
| 2025 (09/07) | `LC08_L2SP_202034_20250709_20250715_02_T1` | `_ST_B10.TIF`, `_ST_QA.TIF`, `_QA_PIXEL.TIF`, `_MTL.txt` |

Peso por escena: `ST_B10` 85–87 MB, `ST_QA` 23–30 MB, `QA_PIXEL` 0,5–1,4 MB, `MTL` unos 15 KB. Total: unos 335 MB.

Las tres son Landsat 8 y no tienen relleno ni nubes marcadas en `QA_PIXEL` sobre una caja aproximada de Sevilla (lon -6,03 a -5,94; lat 37,35 a 37,42; no es el límite municipal).

Los 12 ficheros se listan en `raw/raw_manifest.csv`, con su tamaño (`bytes`) y SHA-256.

Con el AOI (misma caja lon/lat reproyectada a UTM 29N) cada escena produce **73.158 píxeles**, es decir **≈219.474 filas** en la tabla combinada. Estadísticos observados (ANTES de limpiar, `lst_c` en °C): mediana 45,8 / 45,0 / 49,7 y máximo 56,8 / 59,4 / 68,1 para 2023 / 2024 / 2025; `qa_k_max` 2,30 / 2,37 / 3,11 K. La limpieza descarta agua (y cualquier fill/nube/sombra/cirro/nodata/rango fuera de dominio) con `motivo_descarte`, conservando 212.798 filas válidas (96,8–97,2% por escena).

## 4. Cómo obtener los 12 ficheros

### Opción A — ZIP compartido (acordada por el equipo)
1. Descargar `lst_sevilla_3escenas.zip` desde [el siguiente enlace de Drive](https://drive.google.com/file/d/1LA6-u3soPRlRjlk791VFfnnBQiVc5Nq6/view?usp=drive_link). Solo acceso para los integrantes del proyecto
2. Extraer una carpeta por escena en `data/raw/<scene_id>/`.
3. Verificar `bytes` y `sha256` contra `raw/raw_manifest.csv` (sección 5).

### Opción B — descarga manual desde EarthExplorer
1. En EarthExplorer, elegir el dataset `Landsat 8-9 OLI/TIRS C2 L2`.
2. En *Additional Criteria*, poner WRS Path `202` y WRS Row `34`.
3. Buscar julio de 2023, 2024 y 2025 y localizar los tres `scene_id` de la sección 3.
4. En las opciones de descarga: *Level-2 Surface Temperature Bands* → *Select Files* → marcar `ST_B10.TIF`, `ST_QA.TIF`, `QA_PIXEL.TIF` y `MTL.txt`.
5. Guardar sin renombrar en `data/raw/<scene_id>/`.

> Para descargar hay que iniciar sesión en EarthExplorer.

## 5. Verificación de integridad

`raw/raw_manifest.csv` contiene `scene_id, banda, fichero, bytes, sha256`. Para comprobar un fichero:

```python
import hashlib
from pathlib import Path

p = Path("data/raw/SCENE_ID/NOMBRE_FICHERO.TIF")
print(hashlib.sha256(p.read_bytes()).hexdigest())
```

Si el hash no coincide con el manifest, volver a descargar ese fichero.

## 6. Variables y unidades

| Fichero | Variable | Conversión |
|---|---|---|
| `ST_B10.TIF` | LST en DN (`uint16`), rejilla entregada 30 m (térmica nativa ~100 m, remuestreada por USGS C2 L2) | `K = DN * SCALE_FACTOR + ADD_OFFSET` (C2 L2: 0.00341802, 149.0); `°C = K - 273.15` |
| `ST_QA.TIF` | Incertidumbre de LST | `K = DN * 0.01` |
| `QA_PIXEL.TIF` | Máscara de bits | bit 0 relleno, 1 nube dilatada, 2 cirro, 3 nube, 4 sombra, 5 nieve, 6 despejado, 7 agua |
| `MTL.txt` | Metadatos | escala/offset oficiales, fecha y hora de adquisición |

**LST es temperatura superficial diurna, no temperatura del aire.**

## 7. Dónde está la salida y cómo generarla

**Pipeline (reproducible):** desde la raíz del repo:

```bash
python -m src.pipeline
```

Genera en `data/silver/`:
- `lst_sevilla_muestra.csv` (tabla completa, con flags `qa_*`, `valido`, `motivo_descarte`, `lst_c_alta`, `flag_qa_k_gt2`).
- `lst_<YYYYMMDD>_clean.tif` por escena (LST en °C, `nodata=-9999`, mismo `crs`/`transform` que la escena recortada).
- `lst_sevilla_bbox.geojson` (AOI para visualización).
- **Parquet — opcional, no incluido**: `lst_sevilla_muestra.parquet` solo se genera si `pyarrow` está instalado; no forma parte de la entrega.

**Paso 1 (ANTES, sin limpiar):** el notebook [`../notebooks/tiff_a_dataframe.ipynb`](../notebooks/tiff_a_dataframe.ipynb) importa `src.pipeline` y construye la tabla en memoria (≈219.474 filas) para inspección.

Columnas base: `scene_id, fecha, sensor, fila, col, x, y, lst_dn, qa_dn, qa_pixel, lst_k, lst_c, qa_k`. `fila`/`col` + `transform`/`crs` permiten reconstruir el GeoTIFF. La escala/offset se leen del `MTL.txt`.

## 8. Qué NO se sube a GitHub y por qué

- `data/raw/*`: cientos de MB en la descarga completa y se mantiene en local.
- `*_urls.tsv`: URLs firmadas caducadas y posibles tokens.
- `.env` y credenciales: secretos.
- Temporales (`*.tmp`, `*.bak`).

## 9. Limitaciones

LST superficial ≠ temperatura del aire; solo observaciones diurnas (11:02 UTC, 13:02 hora oficial peninsular en las tres escenas); revisita limitada y nubosidad; resolución térmica efectiva ~100 m, entregada/remuestreada a 30 m por USGS en C2 L2; solo tres días sueltos de julio y una ciudad.
