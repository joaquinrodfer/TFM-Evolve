# Estado de fuentes — Actividad 2 (UHI Sevilla)

Resumen común a todas las ramas para ver de un vistazo **qué fuentes están verificadas y qué falta**.
Referencia temporal: **04/07/2023 · 22/07/2024 · 09/07/2025** (LST Landsat y AEMET).
Estado al cierre de la sesión del 27/12/2026: **10 de 10 fuentes descargadas y verificadas**.
No se mergea ninguna rama hasta recibir instrucción explícita del grupo.

## 1. Fuentes verificadas (10)

| Fuente | Alineación | Qué hay | Granularidad / variables clave |
|---|---|---|---|
| **LST Landsat 8 C2 L2 (USGS)** | Exacta (3 días) | 3 escenas × 4 ficheros = 12 (`ST_B10`, `ST_QA`, `QA_PIXEL`, `MTL`); `202034`, EPSG:32629 | 1 fila = 1 px 30 m (térmica ~100 m); 219.474 → **212.798 válidas**; LST diurna a 11:02 UTC; silver listo (CSV + 3 GeoTIFFs + GeoJSON) |
| **AEMET OpenData** | Exacta (3 días) | 8 JSON mensuales + 3 días en `aemet/<YYYYMMDD>/` (`5783`, `5790Y`) | 1 fila = 1 día/estación; 1.447 filas, 16 estaciones; `tmed/tmin/tmax`, `hrMedia`, etc.; temperatura del aire, no hora de paso |
| **INE renta + población** | Anual 2023/2024/2025 | CSV `31205` (renta) y `31213` (demografía) + `seccionado_{2023,2024,2025}.zip` | Agregado por sección censal (`CUSEC`); CSV 2015–2024 (sin CSV 2025); 521 secciones Sevilla en seccionado 2024 vs 542 en CSV |
| **CNIG límite municipal** | Vigente 26/11/2026 | 7 ficheros Shapefile ETRS89 (EPSG:4258) + Leeme + metadatos | 1 fila = 1 municipio (`NATCODE`=34014141091, Sevilla); ~40 m de incertidumbre; históricos 23/24 en GeoPackage pendientes |
| **Catastro INSPIRE edificios** | Vigente 21/08/2026 | `A.ES.SDGC.BU.41900.zip` + `Licencia.pdf` | GML 2D EPSG:25830, sin altura/uso/titulares; solo uso de información transformada (no difundir original) |
| **TCD Copernicus (arbolado)** | 2023 + 2024 (no existe 2025) | Tesela `E29N17` R10m: 2 ZIP verificados 2/2 | Banda `uint8` 0–100 % de cobertura de copa, 10 m EPSG:3035 (reproyectar y agregar a 30 m); 90,8 % = 0 en AOI, media 5,0 |
| **Urban Atlas (uso del suelo)** | **2021** (`ES004L3_SEVILLA`; sin 2023–2025) | `CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831.zip` (128.373.220 bytes = `ContentLength` OData; SHA-256 `71305ecc…5ed36`) | ZIP con `.fgb` (128.195.072 bytes), `.xml` ISO19115 y leyendas; vector 0,25 ha, EPSG:3035; 17 clases urbanas + 9 rurales |
| **Imperviousness Density (HRL)** | **2024** (no existe 2025) | Tesela `E29N17` R10m: `CLMS_NVLCC_IMD_S2024_R10m_E29N17_03035_V01_R01.zip` (5.735.251 bytes, SHA-256 `a6afc4aa…1a1b9b`) | `.tif` 10.000 × 10.000 px `uint8` LZW a 10 m EPSG:3035; % de sellado artificial; descargado en WEkEO con `year=2024` (año único) |
| **Sentinel-2 L2A (NDVI)** | Mejor pasada limpia de julio 2023/2024/2025 (`T30STG`) | 3 ZIP `.SAFE` sin descomprimir en `raw/sentinel2/`, 3/3 `OK` (1.221.111.485 / 1.221.675.040 / 1.232.958.697 bytes; SHA-256 `736bd112…997a`, `97860890…db9`, `56167065…dde5`) | Bandas de 10–60 m; NDVI = (B8 − B4)/(B8 + B4); id 2023 reprocesado `…_20241018T205536.SAFE` |
| **Albedo derivado de Sentinel-2** | Misma pasada que NDVI | Reutiliza los 3 ZIP verificados de `raw/sentinel2/`, 3/3 `OK` en su rama | Albedo (fórmula de Liang) a partir de las bandas Sentinel-2 |

Detalles de cada fuente: [`fichas_fuentes_islas_de_calor.md`](./fichas_fuentes_islas_de_calor.md) (ficha propia de cada rama),
[`../data/notas.md`](../data/notas.md) (muestra, alineación y verificación) y `data/raw/raw_manifest.csv` (solo en la rama de cada fuente).
Nota sobre TCD: consultado el OData de CDSE el 25/12/2026, `CLMS_HRLVLCC_TCD_S2025*` sobre `E29N17` devuelve 0 productos; la serie termina en 2024 y se usa 2024 como época más cercana para 2025.

## 2. Fuentes pendientes (0)

Todas las fuentes están descargadas y verificadas frente a su manifest. Queda la revisión final y, si el grupo lo autoriza explícitamente, el merge a `DEV`.

## 3. Verificación y sincronización

Para comprobar el raw de una rama frente a su `data/raw/raw_manifest.csv`, usar el fragmento de la sección 4 de [`../data/notas.md`](../data/notas.md).

Documento **común e idéntico en las 10 ramas** `feat/fuente-*`, junto con `README.md`, `specs_TODO.md` y `data/notas.md`.
Son **propios de cada rama**: `docs/fichas_fuentes_islas_de_calor.md`, `src/descarga_<fuente>.py`, `data/raw/raw_manifest.csv` y el raw local.
Cada vez que se cierre una fuente: importar y verificar hashes en su rama → actualizar manifest y ficha → re-sincronizar los 4 documentos comunes en las 10 ramas → commit y push de esa rama.
