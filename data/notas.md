# Notas — carpeta `data`

Documentación de la carpeta `data`: qué hay, de dónde sale cada fuente, cómo
obtener el raw, cómo comprobar su integridad, qué variables incluye y cómo
generar la salida limpia (silver). Las condiciones de uso, licencia y privacidad
de cada fuente están en [`docs/fichas_fuentes_islas_de_calor.md`](../docs/fichas_fuentes_islas_de_calor.md).

## 1. Contenido de esta carpeta

- `raw/`: ficheros originales, sin transformar, uno por fuente. **No se suben** a
  GitHub (solo se versiona `raw/raw_manifest.csv`).
  - Landsat: `raw/<scene_id>/` (sin subcarpeta `landsat/`).
  - Resto de fuentes: `raw/<fuente>/` (`cnig/`, `tcd/`, `ine/`, `aemet/`).
- `raw/raw_manifest.csv`: inventario del raw (ruta, tamaño y SHA-256). **Sí se
  versiona**. La columna `ruta` es relativa a `data/raw/`.
- `silver/`: salida limpia generada por el pipeline (CSV principal, GeoTIFF
  limpio por escena y GeoJSON del AOI). El Parquet es opcional y no se incluye.
- `notas.md`: este archivo.

Las rutas se configuran con la variable de entorno `UHI_DATA_RAW`; por defecto se
usa `data/raw/` relativa al repo. No se usan rutas absolutas de ningún ordenador.

## 2. Fuentes con muestra real

| Fuente | Carpeta en `raw/` | Qué hay | Para qué sirve | Acceso |
|---|---|---|---|---|
| Landsat 8 C2 L2 (USGS) | `<scene_id>/` | 3 escenas × 4 ficheros (12) | Temperatura superficial (LST) | 01/12/2026 |
| Límite municipal (CNIG) | `cnig/` | Capa de recintos municipales y documentación | Recorte del AOI de Sevilla | 06/12/2026 |
| Tree Cover Density (Copernicus) | `tcd/` | Tesela E29N17 de 2024 (zip) | Cobertura de arbolado | 06/12/2026 |
| Renta y población por sección (INE) | `ine/` | 2 CSV y seccionado de 2024 (zip) | Vulnerabilidad de la población | 06/12/2026 |
| AEMET OpenData | `aemet/` | Estaciones y datos diarios de julio 2023-2025 (8 JSON) | Temperatura del aire | 10/12/2026 |

El resto de fuentes propuestas, de ampliación o descartadas, no se han probado;
ver sus fichas. Las tres escenas Landsat son Landsat 8 y no tienen relleno ni
nubes marcadas en `QA_PIXEL` sobre la caja de Sevilla (lon -6,03 a -5,94; lat
37,35 a 37,42; no es el límite municipal).

## 3. Cómo obtener el raw

### Opción A — ZIP compartido (acordada por el equipo)

1. Descargar `raw_sevilla_2026-12-10.zip` (unos 500 MB) desde Drive:
   **[enlace pendiente de añadir tras subir el zip]**.
2. **Extraerlo dentro de `data/raw/`**, de forma que aparezcan directamente las
   carpetas de cada fuente (`<scene_id>/`, `cnig/`, `ine/`, `tcd/`, `aemet/`),
   sin carpeta intermedia.
3. Verificar con el manifest (sección 4).

### Opción B — descarga manual de cada fuente

- **Landsat:** en [EarthExplorer](https://earthexplorer.usgs.gov/) (cuenta
  gratuita), dataset `Landsat 8-9 OLI/TIRS C2 L2`, WRS Path `202` y Row `34`,
  julio de 2023, 2024 y 2025. En las opciones de descarga: *Level-2 Surface
  Temperature Bands*, *Select Files*, y marcar `ST_B10.TIF`, `ST_QA.TIF`,
  `QA_PIXEL.TIF` y `MTL.txt`. Guardar sin renombrar en `data/raw/<scene_id>/`.
- **CNIG:** en el [Centro de Descargas del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos),
  descargar el Shapefile "Límites y Unidades Administrativas Actuales" (157 MB).
  Solo se usa la capa `recintos_municipales_inspire_peninbal_etrs89`; el resto del
  paquete (líneas límite, Canarias, Ceuta y Melilla) no se usa.
- **TCD:** en el [Copernicus Browser](https://browser.dataspace.copernicus.eu/)
  (cuenta gratuita de Copernicus Data Space), capa "TCD 10m Yearly", buscar
  productos sobre Sevilla y descargar la tesela
  `CLMS_HRLVLCC_TCD_S2024_R10m_E29N17_03035_V01_R00` (la que contiene Sevilla).
- **INE:** tablas [31205](https://www.ine.es/jaxiT3/Tabla.htm?t=31205&L=0)
  (renta) y [31213](https://www.ine.es/jaxiT3/Tabla.htm?t=31213&L=0)
  (demográficos) del Atlas de distribución de renta de los hogares, provincia de
  Sevilla, con todos los indicadores, en CSV; y `seccionado_2024.zip` de
  [Cartografía secciones censales](https://www.ine.es/dyngs/DAB/index.htm?cid=1389).
- **AEMET:** pedir una clave gratuita en
  [AEMET OpenData](https://opendata.aemet.es/centrodedescargas/altaUsuario),
  guardarla en un fichero `.env` en la raíz del repo (`AEMET_API_KEY=...`) y
  ejecutar `python src/descarga_aemet.py` ([código](../src/descarga_aemet.py)).
  Descarga el inventario de estaciones y los datos diarios de julio de 2023, 2024
  y 2025 de la provincia de Sevilla; no sobrescribe lo ya descargado.

Los zips de TCD y del seccionado del INE se guardan **sin descomprimir**.

Con el AOI (misma caja lon/lat reproyectada a UTM 29N) cada escena produce
**73.158 píxeles**, es decir **≈219.474 filas** en la tabla combinada.

## 4. Verificación de integridad

`raw/raw_manifest.csv` tiene las columnas `scene_id, banda, fichero, bytes,
sha256, fuente, ruta`. `ruta` es relativa a `data/raw/`; `scene_id` y `banda`
solo se rellenan en Landsat. Para comprobar todo el raw desde la raíz del repo:

```python
import csv, hashlib
from pathlib import Path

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

Un registro = un píxel de 30 m en una escena y fecha (`scene_id`, fila, columna).
CRS leído del ráster (EPSG:32629).

| Fichero | Variable | Conversión |
|---|---|---|
| `ST_B10.TIF` | LST en DN (`uint16`; sin dato = 0), rejilla entregada 30 m (térmica nativa ~100 m, remuestreada por USGS C2 L2) | `K = DN * SCALE_FACTOR + ADD_OFFSET` (C2 L2: 0.00341802, 149.0); `°C = K - 273.15` |
| `ST_QA.TIF` | Incertidumbre de LST (`int16`; sin dato = -9999) | `K = DN * 0.01` |
| `QA_PIXEL.TIF` | Máscara de bits | bit 0 relleno, 1 nube dilatada, 2 cirro, 3 nube, 4 sombra, 5 nieve, 6 despejado, 7 agua |
| `MTL.txt` | Metadatos | escala y offset oficiales, fecha y hora de adquisición |

Escenas (WRS-2 path 202, row 034; el path 201 se descartó porque Sevilla cae en
su zona sin dato):

| Verano | Scene ID |
|---|---|
| 2023 (04/07) | `LC08_L2SP_202034_20230704_20230717_02_T1` |
| 2024 (22/07) | `LC08_L2SP_202034_20240722_20240731_02_T1` |
| 2025 (09/07) | `LC08_L2SP_202034_20250709_20250715_02_T1` |

Estadísticos observados (ANTES de limpiar, `lst_c` en °C): mediana 45,8 / 45,0 /
49,7 y máximo 56,8 / 59,4 / 68,1 para 2023 / 2024 / 2025; `qa_k_max` 2,30 / 2,37
/ 3,11 K. La limpieza descarta agua (y cualquier fill/nube/sombra/cirro/nodata o
rango fuera de dominio) con `motivo_descarte`, conservando 212.798 filas válidas
(96,8–97,2 % por escena).

La LST es temperatura superficial diurna, no temperatura del aire. Adquisición a
las 11:02 UTC (13:02 hora oficial).

### Límite municipal (CNIG)

Un registro = un municipio (polígono), en ETRS89 (EPSG:4258). Campos clave:
`NATCODE` y `NAMEUNIT`. Sevilla: `NATCODE` = 34014141091. Hay que reproyectarlo
al CRS del ráster.

### Tree Cover Density (Copernicus)

Un registro = un píxel de 10 m (rejilla de 10.000 x 10.000 píxeles), una banda
`uint8` con el porcentaje de cobertura de copa (0 a 100; 0 = sin arbolado). CRS
EPSG:3035, que hay que reproyectar y agregar a 30 m para combinarlo con Landsat.

### Renta y población por sección (INE)

Los CSV están en formato largo: una fila = unidad territorial (municipio,
distrito o sección), indicador y periodo (2015 a 2024), con separador `;`,
decimal con coma y miles con punto. La sección se identifica con `CUSEC` (10
dígitos) en la cartografía y con el código al inicio del texto en los CSV. Hay
valores ausentes (vacíos o con ".") por aclarar. El seccionado de 2024 (ETRS89
UTM 30N) tiene 521 secciones en Sevilla frente a las 542 de los CSV.

### Temperatura del aire (AEMET)

Un registro = un día en una estación (`indicativo`, `fecha`). Variables clave:
`tmed`, `tmin`, `tmax` (°C) y `hrMedia` (%). Los JSON están en ISO-8859-15 y los
valores son texto con coma decimal. Estaciones más cercanas a la ciudad: `5783`
(aeropuerto) y `5790Y` (Tablada).

### Columnas de la tabla silver

Una fila representa un píxel de la rejilla de 30 m en una escena y fecha. Las
unidades no están codificadas en los tipos de Pandas; se indican aquí.

| Columna | Tipo | Unidad / significado | Nodata |
|---|---|---|---|
| `scene_id` | texto | Identificador de la escena Landsat | — |
| `sensor` | texto | `SENSOR_ID` del MTL (p. ej. `OLI_TIRS`) | — |
| `fecha` | fecha | `DATE_ACQUIRED` (YYYY-MM-DD) | — |
| `fila`, `col` | entero | Posición del píxel dentro del recorte | — |
| `x`, `y` | float | Centro del píxel en UTM 29N (EPSG:32629), metros | — |
| `lst_dn` | uint16 | DN crudo de `ST_B10` | 0 |
| `qa_dn` | int16 | DN crudo de `ST_QA` | -9999 |
| `qa_pixel` | entero | Máscara de bits de `QA_PIXEL` | — |
| `lst_k` | float | LST en kelvin: `lst_dn * scale + offset` | — |
| `lst_c` | float | LST en °C: `lst_k - 273.15` | — |
| `qa_k` | float | Incertidumbre LST en K: `qa_dn * 0.01` | — |
| `qa_*` | bool | Flags de calidad por bit de `QA_PIXEL` | — |
| `valido` | bool | Si el píxel pasa las reglas de limpieza | — |
| `motivo_descarte` | texto | Primer motivo de descarte, o vacío si es válido | — |
| `lst_c_alta` | bool | Marca `lst_c > 60 °C`; no descarta | — |
| `flag_qa_k_gt2` | bool | Marca `qa_k > 2 K`; no descarta | — |

## 6. Cómo generar la salida (silver)

**Pipeline (reproducible):** desde la raíz del repo:

```bash
python -m src.pipeline
```

Genera en `data/silver/`:

- `lst_sevilla_muestra.csv` (tabla completa, con flags `qa_*`, `valido`,
  `motivo_descarte`, `lst_c_alta`, `flag_qa_k_gt2`).
- `lst_<YYYYMMDD>_clean.tif` por escena (LST en °C, `nodata=-9999`, mismo
  `crs`/`transform` que la escena recortada).
- `lst_sevilla_bbox.geojson` (AOI para visualización).
- **Parquet — opcional, no incluido**: `lst_sevilla_muestra.parquet` solo se
  genera si `pyarrow` está instalado; no forma parte de la entrega.

Columnas base: `scene_id, fecha, sensor, fila, col, x, y, lst_dn, qa_dn,
qa_pixel, lst_k, lst_c, qa_k`. `fila`/`col` + `transform`/`crs` permiten
reconstruir el GeoTIFF. La escala/offset se leen del `MTL.txt`. Hoy el pipeline
solo procesa Landsat; las demás fuentes aún no se han integrado.

`motivo_descarte` guarda el primer criterio aplicable, en este orden: `fill_dn0`,
`qa_nodata`, `qa_fill`, `nube_dilatada`, `cirro`, `nube`, `sombra_nube`, `agua`,
`qa_k_alta` y `lst_fuera_rango`. Los umbrales y detalles están definidos en
[`src/config.py`](../src/config.py) y [`src/pipeline.py`](../src/pipeline.py).

**Paso 1 (ANTES, sin limpiar):** el notebook
[`../notebooks/tiff_a_dataframe.ipynb`](../notebooks/tiff_a_dataframe.ipynb)
importa `src.pipeline` y construye la tabla en memoria (≈219.474 filas) para
inspección.

## 7. Qué no se sube a GitHub y por qué

- `data/raw/*`: cientos de MB. Solo se versiona el manifest.
- `*_urls.tsv`: URLs firmadas caducadas y posibles tokens.
- `.env`, claves de API y credenciales: secretos (por ejemplo, la clave de AEMET,
  que se guarda en `.env`).
- Temporales (`*.tmp`, `*.bak`).

## 8. Limitaciones

- **Landsat:** LST superficial ≠ temperatura del aire; solo observaciones diurnas
  (11:02 UTC, 13:02 hora oficial peninsular en las tres escenas); revisita
  limitada y nubosidad; resolución térmica efectiva ~100 m, entregada/remuestreada
  a 30 m por USGS en C2 L2; solo tres días sueltos de julio y una ciudad.
- **Límite municipal:** la geometría tiene una incertidumbre de unos 40 m.
- **TCD:** una sola tesela y un solo año (2024); resolución de 10 m distinta de la
  de Landsat.
- **INE:** el seccionado de 2024 no incluye 21 de las 542 secciones de Sevilla que
  aparecen en los CSV.
- **AEMET:** datos diarios y puntuales, que no coinciden con la hora de paso de
  Landsat; julio de 2024 está incompleto en algunas estaciones.
