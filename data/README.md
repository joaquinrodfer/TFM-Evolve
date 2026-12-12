# Datos de la Actividad 1 (Sevilla)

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
Este documento explica qué datos hay, dónde se guardan, cómo obtenerlos y cómo comprobar que son los mismos para todo el equipo. Las condiciones de uso, la privacidad y la cobertura de cada fuente están en sus fichas: [`docs/fichas_fuentes_islas_de_calor.md`](../docs/fichas_fuentes_islas_de_calor.md).

## 1. Contenido de esta carpeta

- `raw/`: ficheros originales, sin transformar, uno por fuente. **No se suben** a GitHub (solo se versiona `raw/raw_manifest.csv`).
- `raw/raw_manifest.csv`: inventario del raw (31 ficheros) con ruta, tamaño y SHA-256.
- `silver/`: salida limpia (CSV, Parquet y GeoTIFF). Se versiona solo si la licencia y el contenido lo permiten.
- `README.md`: este archivo.

Las rutas se configuran con la variable de entorno `UHI_DATA_RAW`; por defecto se usa `data/raw/` relativa al repo. No se usan rutas absolutas.

## 2. Fuentes con muestra real

| Fuente | Carpeta en `raw/` | Qué hay | Para qué sirve | Acceso |
|---|---|---|---|---|
| Landsat 8 C2 L2 (USGS) | `landsat/<scene_id>/` | 3 escenas x 4 ficheros (12) | Temperatura superficial (LST) | 01/12/2026 |
| Límite municipal (CNIG) | `cnig/` | Capa de recintos municipales y documentación | Recorte del AOI de Sevilla | 06/12/2026 |
| Tree Cover Density (Copernicus) | `tcd/` | Tesela E29N17 de 2024 (zip) | Cobertura de arbolado | 06/12/2026 |
| Renta y población por sección (INE) | `ine/` | 2 CSV y seccionado de 2024 (zip) | Vulnerabilidad de la población | 06/12/2026 |
| AEMET OpenData | `aemet/` | Estaciones y datos diarios de julio 2023-2025 (8 JSON) | Temperatura del aire | 10/12/2026 |

El resto de fuentes propuestas, de ampliación o descartadas, no se han probado; ver sus fichas.

Las tres son Landsat 8 y no tienen relleno ni nubes marcadas en `QA_PIXEL` sobre una caja aproximada de Sevilla (lon -6,03 a -5,94; lat 37,35 a 37,42; no es el límite municipal).
## 3. Cómo obtener el raw

### Opción A: ZIP compartido (acordada por el equipo)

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
1. Descargar `raw_sevilla_2026-12-10.zip` (unos 500 MB) desde Drive: **[enlace pendiente de añadir tras subir el zip]**.
2. **Extraerlo dentro de `data/raw/`**, de forma que aparezcan directamente `landsat/`, `cnig/`, `ine/`, `tcd/` y `aemet/`, sin carpeta intermedia.
3. Verificar con el manifest (sección 4).

### Opción B: descarga manual de cada fuente

- **Landsat:** en [EarthExplorer](https://earthexplorer.usgs.gov/) (cuenta gratuita), dataset `Landsat 8-9 OLI/TIRS C2 L2`, WRS Path `202` y Row `34`, julio de 2023, 2024 y 2025. En las opciones de descarga: *Level-2 Surface Temperature Bands*, *Select Files*, y marcar `ST_B10.TIF`, `ST_QA.TIF`, `QA_PIXEL.TIF` y `MTL.txt`. Guardar sin renombrar en `landsat/<scene_id>/`.
- **CNIG:** en el [Centro de Descargas del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos), descargar el Shapefile "Límites y Unidades Administrativas Actuales" (157 MB). Solo se usa la capa `recintos_municipales_inspire_peninbal_etrs89`; el resto del paquete (líneas límite, Canarias, Ceuta y Melilla) no se usa.
- **TCD:** en el [Copernicus Browser](https://browser.dataspace.copernicus.eu/) (cuenta gratuita de Copernicus Data Space), capa "TCD 10m Yearly", buscar productos sobre Sevilla y descargar la tesela `CLMS_HRLVLCC_TCD_S2024_R10m_E29N17_03035_V01_R00` (la que contiene Sevilla).
- **INE:** tablas [31205](https://www.ine.es/jaxiT3/Tabla.htm?t=31205&L=0) (renta) y [31213](https://www.ine.es/jaxiT3/Tabla.htm?t=31213&L=0) (demográficos) del Atlas de distribución de renta de los hogares, provincia de Sevilla, con todos los indicadores, en CSV; y `seccionado_2024.zip` de [Cartografía secciones censales](https://www.ine.es/dyngs/DAB/index.htm?cid=1389).
- **AEMET:** pedir una clave gratuita en [AEMET OpenData](https://opendata.aemet.es/centrodedescargas/altaUsuario), guardarla en un fichero `.env` en la raíz del repo (`AEMET_API_KEY=...`) y ejecutar `python src/descarga_aemet.py` ([código](../src/descarga_aemet.py)). Descarga el inventario de estaciones y los datos diarios de julio de 2023, 2024 y 2025 de la provincia de Sevilla; no sobrescribe lo ya descargado.

Los zips de TCD y del seccionado del INE se guardan **sin descomprimir**.

## 4. Verificación de integridad

`raw/raw_manifest.csv` tiene las columnas `scene_id, banda, fichero, bytes, sha256, fuente, ruta`. `ruta` es relativa a `data/raw/`; `scene_id` y `banda` solo se rellenan en Landsat. Para comprobar todo el raw desde la raíz del repo:

```python
import csv, hashlib
from pathlib import Path

p = Path("data/raw/SCENE_ID/NOMBRE_FICHERO.TIF")
print(hashlib.sha256(p.read_bytes()).hexdigest())
raw = Path("data/raw")
for r in csv.DictReader(open(raw / "raw_manifest.csv", encoding="utf-8")):
    p = raw / r["ruta"]
    ok = p.is_file() and p.stat().st_size == int(r["bytes"]) \
        and hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
    print("OK " if ok else "FALLA", r["ruta"])
```

Si algún fichero falla, volver a descargarlo o a extraer el zip.

## 5. Variables clave

### Landsat

Un registro = un píxel de 30 m en una escena y fecha (`scene_id`, fila, columna). CRS leído del ráster (EPSG:32629).

| Fichero | Variable | Conversión |
|---|---|---|
| `ST_B10.TIF` | LST en DN (`uint16`), rejilla entregada 30 m (térmica nativa ~100 m, remuestreada por USGS C2 L2) | `K = DN * SCALE_FACTOR + ADD_OFFSET` (C2 L2: 0.00341802, 149.0); `°C = K - 273.15` |
| `ST_QA.TIF` | Incertidumbre de LST | `K = DN * 0.01` |
| `ST_B10.TIF` | LST en DN (`uint16`; sin dato = 0) | `K = DN * 0,00341802 + 149,0`; `°C = K - 273,15` |
| `ST_QA.TIF` | Incertidumbre de LST (`int16`; sin dato = -9999) | `K = DN * 0,01` |
| `QA_PIXEL.TIF` | Máscara de bits | bit 0 relleno, 1 nube dilatada, 2 cirro, 3 nube, 4 sombra, 5 nieve, 6 despejado, 7 agua |
| `MTL.txt` | Metadatos | escala y offset oficiales, fecha y hora de adquisición |

Escenas (WRS-2 path 202, row 034; el path 201 se descartó porque Sevilla cae en su zona sin dato):

| Verano | Scene ID |
|---|---|
| 2023 (04/07) | `LC08_L2SP_202034_20230704_20230717_02_T1` |
| 2024 (22/07) | `LC08_L2SP_202034_20240722_20240731_02_T1` |
| 2025 (09/07) | `LC08_L2SP_202034_20250709_20250715_02_T1` |

La LST es temperatura superficial diurna, no temperatura del aire. Adquisición a las 11:02 UTC (13:02 hora oficial).

### Límite municipal (CNIG)

Un registro = un municipio (polígono), en ETRS89 (EPSG:4258). Campos clave: `NATCODE` y `NAMEUNIT`. Sevilla: `NATCODE` = 34014141091. Hay que reproyectarlo al CRS del ráster.

### Tree Cover Density (Copernicus)

Un registro = un píxel de 10 m (rejilla de 10.000 x 10.000 píxeles), una banda `uint8` con el porcentaje de cobertura de copa (0 a 100; 0 = sin arbolado). CRS EPSG:3035, que hay que reproyectar y agregar a 30 m para combinarlo con Landsat.

### Renta y población por sección (INE)

Los CSV están en formato largo: una fila = unidad territorial (municipio, distrito o sección), indicador y periodo (2015 a 2024), con separador `;`, decimal con coma y miles con punto. La sección se identifica con `CUSEC` (10 dígitos) en la cartografía y con el código al inicio del texto en los CSV. Hay valores ausentes (vacíos o con ".") por aclarar. El seccionado de 2024 (ETRS89 UTM 30N) tiene 521 secciones en Sevilla frente a las 542 de los CSV.

### Temperatura del aire (AEMET)

Un registro = un día en una estación (`indicativo`, `fecha`). Variables clave: `tmed`, `tmin`, `tmax` (°C) y `hrMedia` (%). Los JSON están en ISO-8859-15 y los valores son texto con coma decimal. Estaciones más cercanas a la ciudad: `5783` (aeropuerto) y `5790Y` (Tablada).

## 6. Dónde está la salida y cómo generarla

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
Genera en `data/silver/`: `lst_sevilla_muestra.csv` (principal), `lst_sevilla_muestra.parquet` (opcional) y `lst_<fecha>_clean.tif` por escena. La tabla tiene una fila por píxel; el GeoTIFF es la vista espacial derivada con `nodata = -9999`. Hoy el pipeline solo procesa Landsat; las demás fuentes aún no se han integrado.

## 7. Qué no se sube a GitHub y por qué

- `data/raw/*`: cientos de MB. Solo se versiona el manifest.
- `*_urls.tsv`: URLs firmadas caducadas y posibles tokens.
- `.env`, claves de API y credenciales: secretos (por ejemplo, la clave de AEMET, que se guarda en `.env`).
- Temporales (`*.tmp`, `*.bak`).

## 8. Limitaciones

LST superficial ≠ temperatura del aire; solo observaciones diurnas (11:02 UTC, 13:02 hora oficial peninsular en las tres escenas); revisita limitada y nubosidad; resolución térmica efectiva ~100 m, entregada/remuestreada a 30 m por USGS en C2 L2; solo tres días sueltos de julio y una ciudad.
- **Landsat:** LST superficial distinta de la temperatura del aire; solo observaciones diurnas; revisita limitada y nubosidad; resolución térmica efectiva de ~100 m; tres días sueltos de julio.
- **Límite municipal:** la geometría tiene una incertidumbre de unos 40 m.
- **TCD:** una sola tesela y un solo año (2024); resolución de 10 m distinta de la de Landsat.
- **INE:** el seccionado de 2024 no incluye 21 de las 542 secciones de Sevilla que aparecen en los CSV.
- **AEMET:** datos diarios y puntuales, que no coinciden con la hora de paso de Landsat; julio de 2024 está incompleto en algunas estaciones.
