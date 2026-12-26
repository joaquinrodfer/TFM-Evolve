# Estado de fuentes — Actividad 2 (UHI Sevilla)

Resumen común a todas las ramas para ver de un vistazo **qué fuentes están verificadas y qué falta**.
Referencia temporal: **04/07/2023 · 22/07/2024 · 09/07/2025** (LST Landsat y AEMET).
Estado al cierre de la sesión del 26/12/2026: **6 de 10 fuentes descargadas y verificadas**.
No se mergea ninguna rama hasta completar las 10 y recibir instrucción explícita del grupo.

## 1. Fuentes verificadas (6)

| Fuente | Alineación | Qué hay | Granularidad / variables clave |
|---|---|---|---|
| **LST Landsat 8 C2 L2 (USGS)** | Exacta (3 días) | 3 escenas × 4 ficheros = 12 (`ST_B10`, `ST_QA`, `QA_PIXEL`, `MTL`); `202034`, EPSG:32629 | 1 fila = 1 px 30 m (térmica ~100 m); 219.474 → **212.798 válidas**; LST diurna a 11:02 UTC; silver listo (CSV + 3 GeoTIFFs + GeoJSON) |
| **AEMET OpenData** | Exacta (3 días) | 8 JSON mensuales + 3 días en `aemet/<YYYYMMDD>/` (`5783`, `5790Y`) | 1 fila = 1 día/estación; 1.447 filas, 16 estaciones; `tmed/tmin/tmax`, `hrMedia`, etc.; temperatura del aire, no hora de paso |
| **INE renta + población** | Anual 2023/2024/2025 | CSV `31205` (renta) y `31213` (demografía) + `seccionado_{2023,2024,2025}.zip` | Agregado por sección censal (`CUSEC`); CSV 2015–2024 (sin CSV 2025); 521 secciones Sevilla en seccionado 2024 vs 542 en CSV |
| **CNIG límite municipal** | Vigente 26/11/2026 | 7 ficheros Shapefile ETRS89 (EPSG:4258) + Leeme + metadatos | 1 fila = 1 municipio (`NATCODE`=34014141091, Sevilla); ~40 m de incertidumbre; históricos 23/24 en GeoPackage pendientes |
| **Catastro INSPIRE edificios** | Vigente 21/08/2026 | `A.ES.SDGC.BU.41900.zip` + `Licencia.pdf` | GML 2D EPSG:25830, sin altura/uso/titulares; solo uso de información transformada (no difundir original) |
| **TCD Copernicus (arbolado)** | 2023 + 2024 (no existe 2025) | Tesela `E29N17` R10m: 2 ZIP verificados 2/2 | Banda `uint8` 0–100 % de cobertura de copa, 10 m EPSG:3035 (reproyectar y agregar a 30 m); 90,8 % = 0 en AOI, media 5,0 |

Detalles de cada fuente: [`fichas_fuentes_islas_de_calor.md`](./fichas_fuentes_islas_de_calor.md) (ficha propia de cada rama),
[`../data/notas.md`](../data/notas.md) (muestra, alineación y verificación) y `data/raw/raw_manifest.csv` (solo en la rama de cada fuente).
Nota sobre TCD: consultado el OData de CDSE el 25/12/2026, `CLMS_HRLVLCC_TCD_S2025*` sobre `E29N17` devuelve 0 productos; la serie termina en 2024 y se usa 2024 como época más cercana para 2025.

## 2. Fuentes pendientes (4)

| Rama | Alineación esperada | Qué falta | Verificación |
|---|---|---|---|
| `feat/fuente-sentinel2-ndvi` | Mejor pasada limpia de cada julio (`T30STG`) | 3 ZIP `.SAFE` de descarga única desde CDSE (nombres e IDs en `data/notas.md` §3) | `python src/descarga_sentinel2.py --importar <zip>` → 3/3 `OK` + ficha 9 |
| `feat/fuente-albedo-sentinel2` | Misma pasada que NDVI | Reutiliza `raw/sentinel2/`; importar en esta rama | `python src/descarga_sentinel2.py --importar <zip>` → 3/3 `OK` + ficha 10 |
| `feat/fuente-imperviousness-copernicus` | **2024** (época más cercana; no existe 2025) | **Pendiente descarga con sesión WEkEO** (`EO:EEA:DAT:HRL:IMP`) de `Imperviousness Density 2024`, 10 m, tesela `E29N17`; web CLMS en mantenimiento el 26/12/2026; ficha 6 y `src/descarga_imperviousness.py` listos | `python src/descarga_imperviousness.py --importar <fichero>` → `OK` frente al manifest |
| `feat/fuente-urban-atlas` | **2021** (`ES004L3_SEVILLA`; cobertura confirmada en OData) | **Pendiente descarga con sesión web** de `CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831` (id `205cd24b-6ba1-4414-9478-eb24dd97c388`); ficha 7 y `src/descarga_urban_atlas.py` listos | `python src/descarga_urban_atlas.py --importar <fichero>` → `OK` frente al manifest |

## 3. Verificación y sincronización

Para comprobar el raw de una rama frente a su `data/raw/raw_manifest.csv`, usar el fragmento de la sección 4 de [`../data/notas.md`](../data/notas.md).

Documento **común e idéntico en las 10 ramas** `feat/fuente-*`, junto con `README.md`, `specs_TODO.md` y `data/notas.md`.
Son **propios de cada rama**: `docs/fichas_fuentes_islas_de_calor.md`, `src/descarga_<fuente>.py`, `data/raw/raw_manifest.csv` y el raw local.
Cada vez que se cierre una fuente: importar y verificar hashes en su rama → actualizar manifest y ficha → re-sincronizar los 4 documentos comunes en las 10 ramas → commit y push de esa rama.
