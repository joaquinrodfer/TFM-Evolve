# Notas — carpeta `data`

Documentación de la carpeta `data`: qué hay, de dónde sale cada fuente, cómo
obtener el raw, cómo comprobar su integridad, qué variables incluye y cómo
generar la salida limpia (silver). Las condiciones de uso, licencia y privacidad
de cada fuente están en [`docs/fichas_fuentes_islas_de_calor.md`](../docs/fichas_fuentes_islas_de_calor.md).

## 1. Contenido de esta carpeta

- `raw/`: ficheros originales, sin transformar, uno por fuente. **No se suben** a
  GitHub (solo se versiona `raw/raw_manifest.csv`).
  - Landsat: `raw/lst-landsat/<scene_id>/` (prefijo `lst-landsat/` para especificar sensor y fuente).
  - Resto de fuentes: `raw/<fuente>/` (`cnig/`, `catastro/`, `tcd/`, `ine/`,
    `aemet/`, `sentinel2/`). AEMET añade `raw/aemet/<YYYYMMDD>/` para los tres días
    alineados con Landsat.
- `raw/raw_manifest.csv`: inventario del raw (ruta, tamaño y SHA-256). **Sí se
  versiona**, pero **solo en la rama de cada fuente**: no es documento común. La
  columna `ruta` es relativa a `data/raw/`.
- `silver/`: salida limpia generada por el pipeline (CSV principal, GeoTIFF
  limpio por escena y GeoJSON del AOI). El Parquet es opcional y no se incluye.
- `notas.md`: este archivo.

Las rutas se configuran con la variable de entorno `UHI_DATA_RAW`; por defecto se
usa `data/raw/` relativa al repo. No se usan rutas absolutas de ningún ordenador.

## 2. Fuentes con muestra real

| Fuente | Carpeta en `raw/` | Qué hay | Alineación con 04/07/2023 · 22/07/2024 · 09/07/2025 | Acceso |
|---|---|---|---|---|
| Landsat 8 C2 L2 (USGS) | `lst-landsat/<scene_id>/` | 3 escenas × 4 ficheros (12) | **Exacta** (3 días objetivo) | 01/12/2026 |
| AEMET OpenData | `aemet/`, `aemet/<YYYYMMDD>/` | 8 JSON mensuales + 3 días exactos (estaciones `5783`, `5790Y`) | **Exacta** (3 días objetivo) | 10/12/2026; alineación 25/12/2026 |
| Edificios (Catastro INSPIRE) | `catastro/` | `A.ES.SDGC.BU.41900.zip` + `Licencia.pdf` | Vigente `21/08/2026` (época más cercana, sin históricos 23–25) | 25/12/2026, sin login |
| Límite municipal (CNIG) | `cnig/` | 7 ficheros: Shapefile ETRS89 + documentación | Versión actual `26/11/2026` (época más cercana; históricos 2023/2024 pendientes) | 25/12/2026, reCAPTCHA manual |
| Tree Cover Density (Copernicus) | `tcd/` | Tesela `E29N17` R10m: zips de 2023 y 2024 descargados y verificados (2/2) | Anual 2023 + 2024; **no existe 2025** | 06/12/2026 (2024); 25/12/2026 (2023) |
| Renta y población por sección (INE) | `ine/` | 2 CSV + seccionados `2023`, `2024`, `2025` | Anual 2023/2024/2025 (CSV solo hasta 2024) | 06/12/2026; ampliación 25/12/2026 |
| Sentinel-2 L2A (Copernicus) | `sentinel2/` | Pendiente de descarga única | **Mejor pasada de cada julio** (misma tesela `T30STG` para NDVI y albedo) | 25/12/2026, cuenta CDSE gratuita |

Imperviousness Density (2024, 10 m, tesela `E29N17`; no existe 2025) y Urban Atlas
(2021, `ES004L3_SEVILLA`, cobertura confirmada en OData) tienen alineación y script
preparados en sus ramas, pero el raw aún está pendiente de la sesión web del usuario;
ver sus fichas 6 y 7. Las tres escenas
Landsat son Landsat 8 y no tienen relleno ni nubes marcadas en `QA_PIXEL` sobre la
caja de Sevilla (lon -6,03 a -5,94; lat 37,35 a 37,42; no es el límite municipal).

## 3. Cómo obtener el raw

### Opción A — ZIP compartido (acordada por el equipo)

1. Descargar `raw_sevilla_2026-12-10.zip` (unos 500 MB) desde Drive:
   **[enlace pendiente de añadir tras subir el zip]**.
2. **Extraerlo dentro de `data/raw/`**, de forma que aparezcan directamente las
   carpetas de cada fuente (`lst-landsat/`, `cnig/`, `catastro/`, `ine/`, `tcd/`,
   `aemet/`, con `aemet/<YYYYMMDD>/` para los días alineados), sin carpeta intermedia.
3. Verificar con el manifest de la rama correspondiente (sección 4).

### Opción B — descarga manual de cada fuente

- **Landsat:** en [EarthExplorer](https://earthexplorer.usgs.gov/) (cuenta
  gratuita), dataset `Landsat 8-9 OLI/TIRS C2 L2`, WRS Path `202` y Row `34`,
  julio de 2023, 2024 y 2025. En las opciones de descarga: *Level-2 Surface
  Temperature Bands*, *Select Files*, y marcar `ST_B10.TIF`, `ST_QA.TIF`,
  `QA_PIXEL.TIF` y `MTL.txt`. Guardar sin renombrar en `data/raw/lst-landsat/<scene_id>/`.
- **CNIG:** en el [Centro de Descargas del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos)
  hay reCAPTCHA en la descarga (`sec=9000029`, versión actual Shapefile de
  158,83 MB del 26/11/2026; históricos 2023/2024 solo GeoPackage `sec=12969663`
  y `sec=12969664`). Descargar manualmente y ejecutar
  `python src/descarga_cnig.py --extraer <zip>` para extraer conservando la
  estructura y verificar los 7 hashes. Solo se usa la capa
  `recintos_municipales_inspire_peninbal_etrs89`; el resto del paquete no se usa.
- **Catastro:** ATOM público sin login
  (`https://www.catastro.hacienda.gob.es/INSPIRE/buildings/41/ES.SDGC.bu.atom.xml`,
  municipio `41900-SEVILLA`, actualizado `21/08/2026`). Script en la rama
  `feat/fuente-catastro-edificios`: `python src/descarga_catastro.py`
  ([código](../src/descarga_catastro.py)); descarga `A.ES.SDGC.BU.41900.zip` y
  `Licencia.pdf` sin sobrescribir y verifica hashes.
- **TCD:** en el [Copernicus Browser](https://browser.dataspace.copernicus.eu/)
  (cuenta gratuita de Copernicus Data Space), capa "TCD 10m Yearly", tesela
  `E29N17` R10m: `CLMS_HRLVLCC_TCD_S2023_R10m_E29N17_03035_V01_R00` (id OData
  `005100f2-e52a-428d-80e3-c4df91c910c6`, ya descargado e importado con
  `python src/descarga_tcd.py --importar <zip>`) y
  `CLMS_HRLVLCC_TCD_S2024_R10m_E29N17_03035_V01_R00` (id OData
  `b939b291-4b90-420a-bb4b-632890fe547b`), ambos importados con
  `python src/descarga_tcd.py --importar <zip>` y verificados (`Raw de TCD
  completo y verificado frente al manifest.`). No hay edición 2025.
- **Sentinel-2 L2A (NDVI y albedo):** descargados **una sola vez** desde
  [CDSE](https://browser.dataspace.copernicus.eu/) (mejor pasada de cada julio
  sobre `T30STG` (Sevilla), sin credenciales en `.env`), importados y verificados
  3/3 en `feat/fuente-sentinel2-ndvi` y `feat/fuente-albedo-sentinel2`:
  2023 `S2A_MSIL2A_20230730T110621_N0510_R137_T30STG_20241018T205536.SAFE.zip`
  (1.221.111.485 bytes, SHA-256 `736bd112bd260c31227f48bd29eb0379b78e5af2c2388255185fb19c214e997a`,
  id `25cd0cc5-ee22-4913-9b6e-a005b43b788c`; producto reprocesado, antes
  `…_20240913T184310.SAFE` con 0,004409 % nubes);
  2024 `S2B_MSIL2A_20240709T110619_N0510_R137_T30STG_20240709T124154.SAFE.zip`
  (1.221.675.040 bytes, SHA-256 `9786089017ebec4fc937ee38cd264f5bf7c35192561cb09421a2fc74478dbdb9`,
  0,003543 %, id `00e2fc87-194f-4460-b2cc-708b32bacbeb`; alternativa del mismo
  día que LST: `S2A_MSIL2A_20240704T110621_...`, 0,003971 %);
  2025 `S2A_MSIL2A_20250731T110651_N0511_R137_T30STG_20250731T163616.SAFE.zip`
  (1.232.958.697 bytes, SHA-256 `5616706574d2928cca810afecc20a2e71807e2d2b4ee29d672c207edbc9ddde5`,
  0,002004 %, id `b4be5f67-ce0d-49a4-ae1b-d7355bce8d4e`). Los ZIP sin
  descomprimir se guardan en `data/raw/sentinel2/` y comparten raw entre las
  ramas de NDVI y albedo.
- **INE:** tablas [31205](https://www.ine.es/jaxiT3/Tabla.htm?t=31205&L=0)
  (renta) y [31213](https://www.ine.es/jaxiT3/Tabla.htm?t=31213&L=0)
  (demográficos) del Atlas de distribución de renta de los hogares, provincia de
  Sevilla, en CSV (2015–2024); y `seccionado_2023.zip`, `seccionado_2024.zip`,
  `seccionado_2025.zip` de
  [Cartografía secciones censales](https://www.ine.es/dyngs/DAB/index.htm?cid=1389).
- **AEMET:** pedir una clave gratuita en
  [AEMET OpenData](https://opendata.aemet.es/centrodedescargas/altaUsuario),
  guardarla en un fichero `.env` en la raíz del repo (`AEMET_API_KEY=...`) y
  ejecutar `python -m src.aemet.download` (o `python src/descarga_aemet.py` según
  la rama). Además de los 8 JSON mensuales, en `raw/aemet/<YYYYMMDD>/` están los
  días exactos `20230704`, `20240722` y `20250709` (estaciones `5783` y `5790Y`).

Los zips de TCD, INE y Catastro y los `.SAFE` de Sentinel-2 se guardan **sin
descomprimir**. Ningún script de descarga de CDSE guarda usuario/contraseña: la
descarga de TCD y Sentinel-2 se hace una sola vez desde el navegador y se coloca
el fichero en `data/raw/`.

Con el AOI (misma caja lon/lat reproyectada a UTM 29N) cada escena produce
**73.158 píxeles**, es decir **≈219.474 filas** en la tabla combinada.

## 4. Verificación de integridad

`raw/raw_manifest.csv` tiene las columnas `scene_id, banda, fichero, bytes,
sha256, fuente, ruta`. `ruta` es relativa a `data/raw/`; `scene_id` y `banda`
solo se rellenan en Landsat. El manifest es común a las 10 ramas y cubre el raw de las 10 fuentes, pero cada rama tiene físicamente solo su carpeta; para verificar la fuente activa, filtrar por su `fuente` (o usar `src/descarga_<fuente>.py` / `scripts/raw_por_rama.py`). Si se comprueba todo el manifest sin filtrar, las filas de otras fuentes aparecerán como ausentes en esta rama. Además, en esta máquina el raw local de `aemet/` (14 filas; `AEMET_API_KEY` en `.env` local para `src/descarga_aemet.py`) y `lst-landsat/` (12 filas; EarthExplorer) no está descargado: otro compañero lo descargará y entonces se aplica el mismo reparto por rama (`scripts/raw_por_rama.py`).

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
al CRS del ráster. La versión descargada es el Shapefile actual (158,83 MB,
26/11/2026): 7 ficheros verificados en
`raw/cnig/SHP_ETRS89/recintos_municipales_inspire_peninbal_etrs89/`, más
`Leeme BDDAE.pdf` y `20190208MetadatosDivisionesAdministrativas.xml`. Los
históricos 2023/2024 solo están disponibles en GeoPackage y quedan pendientes.

### Edificios (Catastro INSPIRE)

`A.ES.SDGC.BU.41900.zip` contiene GML 2D en EPSG:25830 (`building.gml`,
`buildingpart.gml`, `otherconstruction.gml` y metadatos `dateStamp 2026-08-21`),
sin altura ni uso/plantas. Campos observados: `beginLifespanVersion`,
`conditionOfConstruction`, `dateOfConstruction`, `externalReference` e
`inspireId`. No incluye titulares. `Licencia.pdf` se conserva como referencia
(uso de información transformada permitido; se prohíbe difusión pública por
internet del original).

### Tree Cover Density (Copernicus)

Un registro = un píxel de 10 m (rejilla de 10.000 x 10.000 píxeles), una banda
`uint8` con el porcentaje de cobertura de copa (0 a 100; 0 = sin arbolado). CRS
EPSG:3035, que hay que reproyectar y agregar a 30 m para combinarlo con Landsat.
Tesela `E29N17`: 2023 descargado y verificado (43.218.540 bytes, SHA-256
`4d90bed77df0c0d93403424728f75d974a210640d6b4e8283af84e3d008510ab`) y 2024
descargado y verificado (46.271.739 bytes, SHA-256
`6eabbc3311241df3a170cac8bd0f82931a2e64e4138a2bfa3f0354e771f20104`); 2025 no existe.

### Renta y población por sección (INE)

Los CSV están en formato largo: una fila = unidad territorial (municipio,
distrito o sección), indicador y periodo (2015 a 2024), con separador `;`,
decimal con coma y miles con punto. La sección se identifica con `CUSEC` (10
dígitos) en la cartografía y con el código al inicio del texto en los CSV. Hay
valores ausentes (vacíos o con ".") por aclarar. El seccionado de 2024 (ETRS89
UTM 30N) tiene 521 secciones en Sevilla frente a las 542 de los CSV; se añadieron
los seccionados de 2023 y 2025 (la cartografía de 2025 publicada en 2026, sin CSV
de ese año aún).

### Temperatura del aire (AEMET)

Un registro = un día en una estación (`indicativo`, `fecha`). Variables clave:
`tmed`, `tmin`, `tmax` (°C) y `hrMedia` (%). Los JSON están en ISO-8859-15 y los
valores son texto con coma decimal. Estaciones más cercanas a la ciudad: `5783`
(aeropuerto) y `5790Y` (Tablada). Además de los 8 JSON mensuales de julio
2023–2025, en `raw/aemet/<YYYYMMDD>/` se extrajeron sin transformar las filas de
los días exactos de Landsat (`20230704`, `20240722`, `20250709`).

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

**Paso 1 (ANTES, sin limpiar):** el notebook
[`../notebooks/tiff_a_dataframe.ipynb`](../notebooks/tiff_a_dataframe.ipynb)
importa `src.pipeline` y construye la tabla en memoria (≈219.474 filas) para
inspección.

## 7. Qué no se sube a GitHub y por qué

- `data/raw/*`: cientos de MB. Solo se versiona el manifest.
- `*_urls.tsv`: URLs firmadas caducadas y posibles tokens.
- `.env`, claves de API y credenciales: secretos (por ejemplo, la clave de AEMET,
  que se guarda en `.env`). **No se crea `.env` ni se guardan credenciales de
  Copernicus Data Space**: los productos de CDSE se descargan una sola vez desde
  el navegador y se colocan en local.
- Temporales (`*.tmp`, `*.bak`).

## 8. Limitaciones

- **Landsat:** LST superficial ≠ temperatura del aire; solo observaciones diurnas
  (11:02 UTC, 13:02 hora oficial peninsular en las tres escenas); revisita
  limitada y nubosidad; resolución térmica efectiva ~100 m, entregada/remuestreada
  a 30 m por USGS en C2 L2; solo tres días sueltos de julio y una ciudad.
- **Límite municipal (CNIG):** geometría con ~40 m de incertidumbre, ETRS89
  (EPSG:4258) sin fecha de observación explícita; la versión actual es
  26/11/2026 (los históricos 2023/2024 solo existen en GeoPackage y están
  pendientes de descarga manual con reCAPTCHA). El AOI usado hoy es una caja
  lon/lat, no el límite municipal.
- **Edificios (Catastro):** única versión vigente (21/08/2026), sin series
  2023–2025, sin altura ni uso/plantas, solo 2D; licencia restringe la difusión
  pública del original.
- **TCD:** tesela `E29N17` anual; 2023 y 2024 descargados y verificados, **sin
  edición 2025** (para ese verano se usa 2024 como época más cercana); resolución
  de 10 m distinta de la de Landsat (EPSG:3035).
- **Sentinel-2 (NDVI/albedo):** la alineación es por **mejor pasada de cada julio**
  (no por el día exacto de Landsat, salvo coincidencia); la descarga se hace una
  sola vez con sesión web de CDSE, sin credenciales versionadas.
- **INE:** el seccionado de 2024 no incluye 21 de las 542 secciones de Sevilla que
  aparecen en los CSV; los CSV llegan hasta 2024 y el seccionado de 2025 no tiene
  CSV de renta correspondiente; UTM 30N frente a UTM 29N de la LST.
- **AEMET:** datos diarios y puntuales, que no coinciden con la hora de paso de
  Landsat; julio de 2024 está incompleto en algunas estaciones.
