# Estado de fuentes — Actividad 2 (UHI Sevilla)

Resumen común a todas las ramas para ver de un vistazo **qué fuentes están verificadas y qué falta**.
Referencia temporal: **04/07/2023 · 22/07/2024 · 09/07/2025** (LST Landsat y AEMET).
Estado al cierre de la sesión del 27/12/2026: **10 de 10 fuentes descargadas y verificadas**.
No se mergea ninguna rama hasta recibir instrucción explícita del grupo.

## 1. Fuentes verificadas (10)

| Fuente | Qué mide (dato) | Alineación (días/años) | Qué hay | Granularidad / variables clave |
|---|---|---|---|---|
| **LST Landsat 8 C2 L2 (USGS)** | Temperatura superficial del suelo (LST diurna, °C) | Exacta: 04/07/2023, 22/07/2024, 09/07/2025 | 3 escenas × 4 ficheros = 12 (`ST_B10`, `ST_QA`, `QA_PIXEL`, `MTL`); `202034`, EPSG:32629 | 1 fila = 1 px 30 m (térmica ~100 m); 219.474 → **212.798 válidas**; LST diurna a 11:02 UTC; silver listo (CSV + 3 GeoTIFFs + GeoJSON) |
| **AEMET OpenData** | Temperatura y humedad del aire (observación en estación) | Exacta: 04/07/2023, 22/07/2024, 09/07/2025 (+ contexto mensual julio) | 8 JSON mensuales + 3 días en `aemet/<YYYYMMDD>/` (`5783`, `5790Y`) | 1 fila = 1 día/estación; 1.447 filas, 16 estaciones; `tmed/tmin/tmax`, `hrMedia`, etc. |
| **INE renta + población** | Renta y población por sección censal (socioeconómico) | Anual: 2023, 2024, 2025 (CSV renta/demografía 2015–2024; seccionado 2023–2025) | CSV `31205` (renta) y `31213` (demografía) + `seccionado_{2023,2024,2025}.zip` | Agregado por sección censal (`CUSEC`); 521 secciones Sevilla en seccionado 2024 vs 542 en CSV |
| **CNIG límite municipal** | Límite administrativo municipal (contorno) | Vigente 26/11/2026 (referencia territorial; históricos 2023/2024 en GeoPackage pendientes) | 7 ficheros Shapefile ETRS89 (EPSG:4258) + Leeme + metadatos | 1 fila = 1 municipio (`NATCODE`=34014141091, Sevilla); ~40 m de incertidumbre |
| **Catastro INSPIRE edificios** | Huella/geometría de edificios (construcción) | Vigente 21/08/2026 (referencia espacial) | `A.ES.SDGC.BU.41900.zip` + `Licencia.pdf` | GML 2D EPSG:25830, sin altura/uso/titulares; solo uso de información transformada (no difundir original) |
| **TCD Copernicus (arbolado)** | Cobertura arbórea (% de copa por píxel) | Anual: 2023 y 2024 (no existe 2025; se usa 2024 como época más cercana) | Tesela `E29N17` R10m: 2 ZIP verificados 2/2 | Banda `uint8` 0–100 % de cobertura de copa, 10 m EPSG:3035 (reproyectar y agregar a 30 m); 90,8 % = 0 en AOI, media 5,0 |
| **Urban Atlas (uso del suelo)** | Uso/cobertura del suelo urbano (clases) | Edición 2021 (`ES004L3_SEVILLA`; sin 2023–2025) | `CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831.zip` (128.373.220 bytes = `ContentLength` OData; SHA-256 `71305ecc…5ed36`) | ZIP con `.fgb` (128.195.072 bytes), `.xml` ISO19115 y leyendas; vector 0,25 ha, EPSG:3035; 17 clases urbanas + 9 rurales |
| **Imperviousness Density (HRL)** | Impermeabilización del suelo / sellado artificial (%) de cada píxel | Anual: 2024 (no existe 2025; época más cercana a 2025) | Tesela `E29N17` R10m: `CLMS_NVLCC_IMD_S2024_R10m_E29N17_03035_V01_R01.zip` (5.735.251 bytes, SHA-256 `a6afc4aa…1a1b9b`) | `.tif` 10.000 × 10.000 px `uint8` LZW a 10 m EPSG:3035; % de sellado artificial; descargado en WEkEO con `year=2024` (año único) |
| **Sentinel-2 L2A (NDVI)** | Vigor/salud de la vegetación (NDVI desde reflectancia) | Mejor pasada limpia de julio: 30/07/2023, 09/07/2024, 31/07/2025 (`T30STG`) | 3 ZIP `.SAFE` sin descomprimir en `raw/sentinel2/`, 3/3 `OK` (1.221.111.485 / 1.221.675.040 / 1.232.958.697 bytes; SHA-256 `736bd112…997a`, `97860890…db9`, `56167065…dde5`) | Bandas de 10–60 m; NDVI = (B8 − B4)/(B8 + B4); id 2023 reprocesado `…_20241018T205536.SAFE` |
| **Albedo derivado de Sentinel-2** | Reflectividad/albedo de superficies (0–1) | Misma pasada que NDVI: 30/07/2023, 09/07/2024, 31/07/2025 | Reutiliza los 3 ZIP verificados de `raw/sentinel2/`, 3/3 `OK` en su rama | Albedo (fórmula de Liang) a partir de las bandas Sentinel-2 |

Detalles de cada fuente: [`fichas_fuentes_islas_de_calor.md`](./fichas_fuentes_islas_de_calor.md) (ficha de cada fuente),
[`../data/notas.md`](../data/notas.md) (muestra, alineación y verificación) y `data/raw/raw_manifest.csv` (manifest común a las 10 ramas).
Nota sobre TCD: consultado el OData de CDSE el 25/12/2026, `CLMS_HRLVLCC_TCD_S2025*` sobre `E29N17` devuelve 0 productos; la serie termina en 2024 y se usa 2024 como época más cercana para 2025.

## 2. Raw local pendiente (2 de 10: AEMET y LST Landsat)

El manifest cubre las 10 fuentes y los hashes ya se verificaron en su día, pero en esta máquina **no están descargados** los ficheros raw de `aemet/` (14 filas, 904.632 bytes) ni de `lst-landsat/` (12 filas, 335.391.883 bytes). El raw está gitignored: hacer checkout no lo restaura.

- **AEMET**: `python src/descarga_aemet.py` en `feat/fuente-aemet`; requiere `AEMET_API_KEY` en un `.env` local (nunca versionado), solicitada en https://opendata.aemet.es/centrodedescargas/altaUsuario.
- **LST Landsat**: 3 escenas `LC08_L2SP_202034_*` (4 ficheros cada una) desde EarthExplorer a `data/raw/lst-landsat/<scene_id>/` en `feat/fuente-lst-landsat`, según `data/notas.md`.

**Un compañero se encargará de descargar ambos raws.** Una vez disponibles, se aplica a esas dos ramas el mismo procedimiento que a las anteriores: `python scripts/raw_por_rama.py --cache <ruta>` deja solo su carpeta en `data/raw/` y verifica sus filas contra el manifest común; luego commit/push si cambia algún fichero común. Sin merge a `DEV` sin instrucción explícita del grupo.

## 3. Verificación y sincronización

Para comprobar el raw de la rama activa frente al manifest común `data/raw/raw_manifest.csv` (filtrar por su fuente, p. ej. con su `src/descarga_<fuente>.py`), usar el fragmento de la sección 4 de [`../data/notas.md`](../data/notas.md).

**Comunes e idénticos en las 10 ramas** `feat/fuente-*`: `README.md`, `specs_TODO.md`, `data/notas.md`, `docs/estado_fuentes.md`, `docs/fichas_fuentes_islas_de_calor.md`, `data/raw/raw_manifest.csv` (manifest completo de las 10 fuentes) y `scripts/raw_por_rama.py`.
**Propio de cada rama** (para manipularla por separado): una única carpeta de raw dentro de `data/raw/` (la de su fuente; el resto se conserva en caché local fuera del repo) y `src/descarga_<fuente>.py` (o pipeline LST).
Cada vez que se cierre una fuente: importar y verificar hashes en su rama → actualizar manifest y ficha → re-sincronizar los ficheros comunes en las 10 ramas → commit y push de esa rama. Para cambiar de rama con un solo árbol de trabajo: `python scripts/raw_por_rama.py --cache <ruta>` intercambia la carpeta de raw activa.
