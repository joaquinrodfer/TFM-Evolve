# TFM Evolve

**Estado:** ✅ Actividad 1 cerrada · ✅ Actividad 2 cerrada — 10/10 fuentes alineadas y verificadas (Sevilla)

## Equipo

| Nombre | Usuario de GitHub |
|---|---|
| Vicente Navas | [@VicenteNavas](https://github.com/vicentenr8) |
| Rafa García | [@RafaGarcía](https://github.com/Rafa-Garcia-Data) |
| Joaquín Rodríguez| [@JoaquínRodríguez](https://github.com/joaquinrodfer) |

## Contexto

Cada idea está descrita con problema, usuarios, datos, MVP y medida de éxito en [`docs/entregas/00_ideas.md`](./docs/entregas/00_ideas.md). Cuando recibamos su feedback decidiremos cuál desarrollar y completaremos este README.

Ideas candidatas:
1. Alerta temprana de inundaciones a escala local.
2. Optimización de rutas de transporte público bajo demanda.
3. Estudio de islas de calor urbanas y su relación con el arbolado.

**Idea seleccionada para la Actividad 1:** la número 3, centrada en Sevilla y en la temperatura superficial (LST) diurna de Landsat 8/9 como muestra real de partida.

## Objetivo del proyecto

Detectar y caracterizar patrones de temperatura superficial (islas de calor) en Sevilla para identificar zonas calientes y priorizar actuaciones de mitigación (vegetación, sombra, materiales). El usuario principal es el técnico municipal de urbanismo y medio ambiente.

**Alcance de esta entrega:** LST diurna Landsat 8/9 Collection 2 Level-2 (`ST_B10`) de tres veranos (2023–2025) como muestra real para el análisis UHI. La banda térmica tiene resolución nativa ~100 m (TIRS), remuestreada/interpolada a 30 m por USGS en C2 L2. La selección es provisional pero viable; cualquier cambio de fuente o alcance se documenta aquí con su motivo.

## Entrega 1 — Python (fuentes, EDA y limpieza)

Todos los elementos se enlazan desde este README, según pide la guía:

| Elemento | Enlace | Estado |
|---|---|---|
| Documento central de la entrega | [`docs/entregas/01_python.md`](./docs/entregas/01_python.md) | creado |
| Pipeline ejecutable | [`src/`](./src/) | `python -m src.pipeline` (carga, diagnóstico, limpieza, validación, silver) |
| Exploración, correlaciones y gráficos | [`notebooks/`](./notebooks/) | [`tiff_a_dataframe.ipynb`](./notebooks/tiff_a_dataframe.ipynb) (TIFF→tabla, importa `src/`) y [`01_eda_lst_sevilla.ipynb`](./notebooks/01_eda_lst_sevilla.ipynb) (EDA ejecutado) |
| Obtención de la muestra, variables y silver | [`data/notas.md`](./data/notas.md) | creado, [enlace](https://drive.google.com/file/d/1LA6-u3soPRlRjlk791VFfnnBQiVc5Nq6/view?usp=drive_link) |
| Dependencias | [`requirements.txt`](./requirements.txt) | creado (verificado en Python 3.14.8) |
| Hitos, responsables y checklist | [`specs_TODO.md`](./specs_TODO.md) | en curso |

Convención de código: `src/` contiene el pipeline de limpieza y `notebooks/` solo la exploración; los notebooks **importan** funciones de `src/` para no duplicar el mismo proceso.

## Muestra de datos y política de versionado

- Fuente: Landsat 8/9 C2 L2, bandas `ST_B10` y `ST_QA` (más `QA_PIXEL` y `MTL.txt` para las escenas seleccionadas), descargadas desde EarthExplorer (USGS).
- Muestra evaluable: 3 escenas, una por verano (04/07/2023, 22/07/2024 y 09/07/2025), sensor `LC08`, WRS-2 path/row `202034`, recortada a ~8×8 km en torno a Sevilla (UTM 29N, EPSG:32629). Cada escena da **73.158 píxeles**; total **≈219.474 filas**.
- La descarga completa inicial eran 56 escenas × 2 bandas (5,9 GB; pendiente de confirmar a qué path corresponde). **El raw no se sube a GitHub**: se conserva en local en `data/raw/<scene_id>/` y se documenta cómo obtenerlo en `data/notas.md`.
- La salida limpia se genera en `data/silver/` como CSV (principal), GeoTIFF limpio por escena y GeoJSON del AOI. El Parquet es opcional y **no se incluye** en la entrega. Original y resultado se mantienen separados.
- Granularidad de la tabla: **una fila = un píxel de la rejilla entregada de 30 m en una escena y fecha concretas** (resolución térmica efectiva ~100 m, remuestreada a 30 m por USGS). Identificador: `(scene_id, fila, col)`.
- LST es **temperatura superficial diurna**, no temperatura del aire, derivada de la medida térmica nativa ~100 m y representada en la rejilla de 30 m; esta limitación se mantiene en todas las conclusiones.

### Unidades de las columnas de la tabla

Una fila = un píxel de 30×30 m. Pandas no guarda unidades en el `dtype`, así que se documentan aquí; los valores se obtienen con las conversiones del `MTL.txt`.

| Columna | Tipo | Unidad / significado | Nodata |
|---|---|---|---|
| `scene_id` | texto | Identificador de la escena Landsat | — |
| `sensor` | texto | `SENSOR_ID` del MTL (p. ej. `OLI_TIRS`) | — |
| `fecha` | fecha | `DATE_ACQUIRED` (YYYY-MM-DD) | — |
| `fila`, `col` | entero | Posición del píxel dentro del recorte (adimensional) | — |
| `x`, `y` | float | Metros, centro del píxel en UTM 29N (EPSG:32629) | — |
| `lst_dn` | uint16 | DN crudo de `ST_B10` (adimensional) | 0 |
| `qa_dn` | int16 | DN crudo de `ST_QA` (adimensional) | -9999 |
| `qa_pixel` | entero | Máscara de bits de `QA_PIXEL` (adimensional) | — |
| `lst_k` | float | Temperatura superficial en kelvin (K) = `lst_dn * scale + offset` | — |
| `lst_c` | float | Temperatura superficial en grados Celsius (°C) = `lst_k - 273.15` | — |
| `qa_k` | float | Incertidumbre de la LST en kelvin (K) = `qa_dn * 0.01` | — |
| `qa_*` | bool | Flags por bit de `QA_PIXEL` (`fill`, `nube_dilatada`, `cirro`, `nube`, `sombra_nube`, `nieve`, `despejado`, `agua`) | — |
| `valido` | bool | `True` si el píxel pasa las reglas de limpieza | — |
| `motivo_descarte` | texto | Primera regla que descarta (`fill_dn0`, `qa_nodata`, bits QA, `agua`, `qa_k_alta`, `lst_fuera_rango`) o vacío | — |
| `lst_c_alta` | bool | Marca `lst_c > 60 °C` (no descarta; revisión) | — |
| `flag_qa_k_gt2` | bool | Marca `qa_k > 2 K` (incertidumbre alta, no descarta) | — |

## Registro de decisiones

| Fecha | Decisión | Por qué | Consecuencia |
|---|---|---|---|
| 2026-11-29 | Continuar en el repo de la actividad 0 | Lo pide la guía | No se crea un repo nuevo |
| 2026-11-29 | El GeoTIFF es raw y no se entrega | 5,9 GB no caben en GitHub; la guía prohíbe subir raw | `data/raw/` ignorado; se suben instrucciones + silver pequeño |
| 2026-11-29 | Tabla de 1 fila = 1 píxel para EDA y limpieza | En DS la unidad evaluable es tabular; permite histogramas, QA, validación y reutilización en SQL | `src/` produce la tabla; el GeoTIFF es vista derivada |
| 2026-11-29 | 3 escenas (julio 2023/2024/2025), `LC08`, path/row `201034` | Comparables entre veranos; ~235.000 filas; ejecutable en minutos | Otras 53 escenas fuera de la muestra evaluable, documentadas |
| 2026-11-29 | Descargar `QA_PIXEL` + `MTL.txt` para esas 3 escenas | Máscara real de nubes/sombras/saturación y escala oficial | Se añaden 6 ficheros; `ST_QA` queda como control secundario |
| 2026-11-29 | Silver = CSV principal + Parquet opcional + GeoTIFF limpio por escena | CSV legible para el profesor; Parquet para SQL; GeoTIFF para QGIS | CSV < 50 MB; si se excede, reducir bbox o priorizar Parquet |
| 2026-11-29 | Recorte ~8×8 km en torno a Sevilla, UTM 29N (EPSG:32629) | Muestra manejable con contraste urbano/rural | `BBOX` en `src/config.py`, documentado aquí y en `data/notas.md` |
| 2026-11-29 | `data/notas.md` obligatorio para justificar fuentes | La guía pide origen, licencia, privacidad, frecuencia/cobertura y granularidad/variables | Se enlaza desde este README y desde `01_python.md` |
| 2026-11-29 | `src/` para código, `notebooks/` para exploración | Convención del equipo; la guía prohíbe duplicar el proceso | El notebook importa `src/` |
| 2026-11-29 | `.gitignore` con comentarios de por qué se ignora cada elemento | Evita subir raw, credenciales y temporales sin dejar dudas | Ver `.gitignore` |
| 2026-11-29 | ZIP de 12 ficheros compartido por Drive | 3 escenas × 4 capas (~400 MB) frente a 5,9 GB; Rafa descarga externamente los 3 `QA_PIXEL` que faltan (`MTL` ya está en local) | Enlace placeholder en `data/notas.md`; `data/raw/raw_manifest.csv` con SHA-256 |
| 2026-12-01 | Descartar path/row `201034` y usar `202034` (04/07/2023, 22/07/2024, 09/07/2025); sustituye lo decidido el 29/11 | En las escenas `201034` Sevilla cae en la zona sin datos (DN = 0) | Nueva muestra y manifest; CRS EPSG:32629; 73.158 píxeles por escena, ≈219.474 en total con un recorte de 8×8 km |
| 2026-12-01 | Raw en `data/raw/<scene_id>/` (sin subcarpeta `landsat/`) | Separar fuentes y escenas sin tocar los originales | Rutas corregidas en `README.md` y `data/notas.md` para que coincidan con el árbol real |
| 2026-12-01 | Notebook `notebooks/tiff_a_dataframe.ipynb` = "Paso 1: TIFF→tabla (ANTES)" | Primer entregable concreto antes de refactorizar a `src/`; lee escala/offset del `MTL` y reproyecta el `BBOX` lon/lat a UTM 29N | 3 escenas → 219.474 filas; **la lógica de carga aún vive en el notebook** y debe moverse a `src/pipeline.py` (deuda del Hito 2) |
| 2026-12-01 | `requirements.txt` con numpy/pandas/rasterio y entorno Jupyter | Reproducir el notebook sin instalaciones manuales | Verificado en Python 3.14.8; `pyarrow` (Parquet) y `matplotlib` (EDA) se añadirán al cerrar limpieza y gráficos |
| 2026-12-03 | `src/config.py` y `src/pipeline.py` con la carga (`cargar_escena`, `construir_tabla`, `cargar_tabla`) | Sacar del notebook la lógica reutilizable y que el EDA importe `src/` sin duplicar | Reproduce 219.474 filas; la limpieza y el silver siguen pendientes |
| 2026-12-03 | Notebook `notebooks/01_eda_lst_sevilla.ipynb` (importa `src/`) + `matplotlib` | Cumplir el Hito 4 y obtener evidencias para decidir las reglas del Hito 3 | 12 celdas de código, 4 gráficos, ejecutado con outputs; `matplotlib==3.11.2` en `requirements.txt` |
| 2026-12-08 | Pipeline completo en `src/pipeline.py` (`diagnosticar`, `limpiar`, `validar`, `guardar_silver`, `main`) + GeoJSON AOI | Cerrar Hitos 2-3 con reglas trazables y salida reproducible | 219.474 filas → 212.798 válidas; descartes: agua (6.675) y 1 cirro; sin fill/nodata/nubes |
| 2026-12-08 | Umbral `qa_k <= 3.5 K` y marcar `qa_k>2` / `lst_c>60` sin borrar | 2025 tiene `qa_k` 2.30–3.11 K en toda la escena; umbral 2 K eliminaría la escena más cálida | Se conserva 2025 con flags de incertidumbre/calor extremo para análisis sensible |
| 2026-12-13 | Un solo `README.md` general; subcarpetas usan `notas.md` | Evitar READMEs duplicados y contenido mezclado (`data/README.md` tenía secciones repetidas) | `data/README.md` → `data/notas.md` (desviación de la guía de la Act.1, que lo exigía con ese nombre, anotada aquí) y `data/silver/README.md` → `data/silver/notas.md` |
| 2026-12-25 | Alinear cada fuente con los 3 días de referencia; si no hay serie diaria, coger la época más cercana y documentarla | Las fuentes anuales/vigentes no tienen los días exactos de Landsat/AEMET | Tres días exactos (LST, AEMET); anual 2023/2024/2025 (INE, TCD); vigente o mejor pasada de julio (CNIG, Catastro, Sentinel-2) |
| 2026-12-25 | Sentinel-2 (NDVI y albedo) = mejor pasada limpia de cada julio sobre `T30STG` | Evita forzar coincidencia con el día de LST y asegura cobertura sin nubes | Un único raw `.SAFE` por verano compartido por ambas ramas |
| 2026-12-25 | Cada `src/descarga_<fuente>.py` vive **solo** en su rama; raw y `raw_manifest.csv` tampoco son comunes | Cada fuente tiene su propio script, ficheros y hashes; se fusionarán al cerrar | `README.md`, `specs_TODO.md`, `data/notas.md` y `docs/estado_fuentes.md` se sincronizan idénticos en las 10 ramas; sin merge hasta el final |
| 2026-12-25 | Descarga de CDSE una sola vez desde el navegador, **sin `.env` de credenciales** | El usuario se ha logado en CDSE pero no quiere guardar contraseña en el repo | `OData` público para localizar productos; descarga manual única a `data/raw/`; verificación por SHA-256 |
| 2026-12-25 | CNIG requiere reCAPTCHA manual; se documentan versiones actual y históricas | El Centro de Descargas bloquea la descarga automatizada | `src/descarga_cnig.py --extraer <zip>` extrae y verifica los 7 hashes del manifest |
| 2026-12-28 | Cada rama `feat/fuente-*` tiene físicamente una sola carpeta de raw en `data/raw/` (la de su fuente); `raw_manifest.csv` vuelve a ser común a las 10 ramas | Permite manipular cada fuente por separado sin interferencias del raw de otras | `scripts/raw_por_rama.py` intercambia la carpeta activa con una caché local fuera del repo (`--cache` / `UHI_RAW_CACHE`); prefijo Landsat canónico `lst-landsat/` |
| 2026-12-28 | AEMET y LST Landsat no tienen raw local en esta máquina: AEMET requiere `AEMET_API_KEY` (`.env` local) y LST se descarga de EarthExplorer; otro compañero hará ambas descargas y luego se aplicará el mismo reparto por rama | El manifest ya tiene sus 14 + 12 hashes, pero el raw es gitignored y checkout no lo restaura | Pendiente: verificar `python scripts/raw_por_rama.py --cache <ruta>` en `feat/fuente-aemet` y `feat/fuente-lst-landsat` cuando estén descargados; sin merge sin instrucción |

## Actividad 2 — Estado de fuentes y ramas

Referencia temporal: **04/07/2023 · 22/07/2024 · 09/07/2025** (LST/AEMET). No se mergea ninguna rama hasta completar todas.
Resumen de **qué está verificado y qué falta**, común a todas las ramas: [`docs/estado_fuentes.md`](./docs/estado_fuentes.md).

| Rama | Alineación | Raw local / script | Estado |
|---|---|---|---|
| `feat/fuente-lst-landsat` | Exacta (3 días) | 3 escenas `202034`, `raw/lst-landsat/<scene_id>/` | ⌛ raw local pendiente (otro compañero, EarthExplorer); pipeline en `src/lst_landsat/` |
| `feat/fuente-aemet` | Exacta (3 días) | `raw/aemet/<YYYYMMDD>/` + 8 JSON, `src/descarga_aemet.py` | ⌛ raw local pendiente (otro compañero; requiere `AEMET_API_KEY` en `.env` local) |
| `feat/fuente-ine-poblacion-renta` | Anual 2023/2024/2025 | `raw/ine/seccionado_{2023,2024,2025}.zip` + CSV | ✅ descargado (`789e1f6`) |
| `feat/fuente-limite-municipal-cnig` | Vigente 26/11/2026 (históricos 23/24 pendientes) | 7 ficheros `raw/cnig/`, `src/descarga_cnig.py` | ✅ verificado 7/7 (`b85317b`) |
| `feat/fuente-catastro-edificios` | Vigente 21/08/2026 | `A.ES.SDGC.BU.41900.zip` + `Licencia.pdf`, `src/descarga_catastro.py` | ✅ verificado 2/2 (`5b42d59`) |
| `feat/fuente-tcd-copernicus` | Anual 2023 + 2024 (sin 2025) | `python src/descarga_tcd.py` → 2/2 `OK` (`3479702`) | ✅ descargado y verificado |
| `feat/fuente-sentinel2-ndvi` | Mejor pasada de cada julio (`T30STG`) | 3 `.SAFE` compartidos con albedo, `src/descarga_sentinel2.py`, ficha 9 | ✅ descargado y verificado 3/3 (`3a4c3c1`) |
| `feat/fuente-albedo-sentinel2` | Misma pasada que NDVI | Hereda `raw/sentinel2/`, `src/descarga_sentinel2.py`, ficha 10 | ✅ descargado y verificado 3/3 (`fcfd7ef`) |
| `feat/fuente-imperviousness-copernicus` | Edición 2024 (época más cercana; sin 2025) | `CLMS_NVLCC_IMD_S2024_R10m_E29N17_03035_V01_R01.zip` (5.735.251 bytes), `src/descarga_imperviousness.py`, ficha 6 | ✅ descargado y verificado 1/1 |
| `feat/fuente-urban-atlas` | Edición 2021 (`ES004L3_SEVILLA`, confirmada) | `CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831.zip` (128.373.220 bytes), `src/descarga_urban_atlas.py`, ficha 7 | ✅ descargado y verificado 1/1 |

**Pendiente de raw local (2/10):** AEMET y LST Landsat no están descargados en esta máquina (el manifest sí guarda sus 14 + 12 hashes). AEMET requiere `AEMET_API_KEY` en un `.env` local sin versionar y LST se obtiene de EarthExplorer; **otro compañero hará ambas descargas**. Cuando estén disponibles, en cada rama se ejecuta `python scripts/raw_por_rama.py --cache <ruta>` para dejar solo su carpeta en `data/raw/` y verificar hashes frente al manifest común, igual que en las otras 8 ramas.

Documentación **común e idéntica en las 10 ramas**: `README.md`, `specs_TODO.md`, `data/notas.md`, `docs/estado_fuentes.md`, `docs/fichas_fuentes_islas_de_calor.md`, `data/raw/raw_manifest.csv` (manifest completo) y `scripts/raw_por_rama.py`. Propio de cada rama: una única carpeta de raw en `data/raw/` y `src/descarga_<fuente>.py` (o pipeline LST).

### Cierre de la Actividad 2 (10/10)

1. **No queda TCD 2025**: verificado en OData el 25/12/2026 (`CLMS_HRLVLCC_TCD_S2025*` → 0 productos); la serie anual termina en 2024 y se documenta 2024 como época más cercana para el verano de 2025. TCD está **cerrado** (2023 + 2024, 2/2 `OK`).
2. **Sentinel-2 L2A (`feat/fuente-sentinel2-ndvi`, `feat/fuente-albedo-sentinel2`)**: **cerrado** — 3 ZIP `.SAFE` de mejor pasada de cada julio sobre `T30STG`, descarga única desde CDSE compartida por ambas ramas: 2023 `…_20241018T205536.SAFE.zip` (1.221.111.485 bytes, SHA-256 `736bd112bd260c31227f48bd29eb0379b78e5af2c2388255185fb19c214e997a`, producto reprocesado, mismo id `25cd0cc5-ee22-4913-9b6e-a005b43b788c`), 2024 `S2B_MSIL2A_20240709T110619_N0510_R137_T30STG_20240709T124154.SAFE.zip` (1.221.675.040 bytes, `9786089017ebec4fc937ee38cd264f5bf7c35192561cb09421a2fc74478dbdb9`), 2025 `S2A_MSIL2A_20250731T110651_N0511_R137_T30STG_20250731T163616.SAFE.zip` (1.232.958.697 bytes, `5616706574d2928cca810afecc20a2e71807e2d2b4ee29d672c207edbc9ddde5`). 3/3 `OK` en ambas ramas, fichas 9 y 10 actualizadas.
3. **Imperviousness (`feat/fuente-imperviousness-copernicus`)**: **cerrado** — vía WEkEO (`EO:EEA:DAT:HRL:IMP`, `year=2024` año único, `resolution=10m`, `productType=Imperviousness Density`), tesela `E29N17`: `CLMS_NVLCC_IMD_S2024_R10m_E29N17_03035_V01_R01.zip` importado con `OK` 1/1 (5.735.251 bytes, SHA-256 `a6afc4aa8900f2ba16c7b0598927fe5febdbbb8c77236d8f5cdbafe1525a1b9b`). La tesela vecina `E28N17` que devolvió WEkEO queda fuera del AOI estricto.
4. **Urban Atlas (`feat/fuente-urban-atlas`)**: **cerrado** — `CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831.zip` descargado e importado con `OK` 1/1 (128.373.220 bytes = `ContentLength` OData; SHA-256 `71305ecccaec48979247cfb6cb5d8d0a43c4cded5ac48812b02518c45361ed36`); licencia EEA confirmada en el `.xml` ISO19115 del ZIP.
5. **Merge a `DEV`**: **NO hacerlo sin instrucción explícita del grupo**. Las 10 ramas quedan pushadas y con los 4 docs comunes idénticos; la integración la ordena el responsable del repositorio.

Cada vez que se cierre una fuente: importar/verificar hashes con su `src/descarga_<fuente>.py` → actualizar `data/raw/raw_manifest.csv` (común) y su ficha → re-sincronizar los ficheros comunes en las 10 ramas → `git add` + commit + push de esa rama. Para trabajar rama por rama con un solo árbol: `python scripts/raw_por_rama.py --cache <ruta>` deja en `data/raw/` solo la carpeta de la rama activa y mantiene las demás en caché local.

## Estructura del repositorio

```text
.
├── README.md                       # Este archivo: decisiones y enlaces
├── specs_TODO.md                   # Hitos, reparto y checklist
├── requirements.txt                # Librerías (numpy, pandas, rasterio, matplotlib, Jupyter)
├── src/                            # Pipeline LST + descarga_<fuente>.py (cada script, solo en su rama)
├── notebooks/
│   ├── tiff_a_dataframe.ipynb      # Paso 1: TIFF → tabla (ANTES, importa src/)
│   └── 01_eda_lst_sevilla.ipynb    # Paso 2: EDA (importa src/)
├── data/
│   ├── notas.md                    # Documento COMÚN: muestra, variables, alineación y silver
│   ├── raw/                        # Original local, NO versionado (por fuente, en su rama)
│   │   ├── lst-landsat/<scene_id>/ # 4 capas por escena (ST_B10, ST_QA, QA_PIXEL, MTL)
│   │   ├── cnig/, catastro/, tcd/, ine/, aemet/, sentinel2/
│   │   └── raw_manifest.csv        # Tamaño y SHA-256 (común a las 10 ramas)
│   └── silver/                     # Salida limpia (CSV, GeoTIFFs, GeoJSON)
│       └── notas.md                # Significado de `motivo_descarte` y salidas
├── docs/
│   ├── estado_fuentes.md                # Documento COMÚN: verificado vs pendiente (10 fuentes)
│   ├── fichas_fuentes_islas_de_calor.md  # Fichas (se actualizan en la rama de cada fuente)
│   └── entregas/
│       ├── 00_ideas.md             # Actividad 0
│       └── 01_python.md            # Entrega de la Actividad 1
└── LICENSE
```

## Puesta en marcha

```bash
# 1. Clonar el repositorio
git clone https://github.com/joaquinrodfer/TFM-Evolve.git
cd TFM-Evolve

# 2. Crear el entorno e instalar dependencias
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Obtener la muestra (instrucciones en data/notas.md) y ejecutar el pipeline
python -m src.pipeline

# 4. Explorar (se ejecutan desde la carpeta notebooks/)
jupyter notebook notebooks/tiff_a_dataframe.ipynb
jupyter notebook notebooks/01_eda_lst_sevilla.ipynb
```

Las rutas a los datos se configuran con la variable de entorno `UHI_DATA_RAW` (o con rutas relativas); no hay rutas absolutas de ningún ordenador. El pipeline genera `data/silver/` (CSV, GeoTIFFs limpios y GeoJSON del AOI).

## Roadmap

- [ ] Recibir feedback sobre las 3 ideas
- [x] Elegir la idea candidata para la Actividad 1 (UHI en Sevilla, LST Landsat)
- [ ] Cerrar el alcance del MVP (la selección actual es provisional)
- [x] Preparar la estructura y el entorno del repositorio
- [x] Verificar y ampliar las fuentes de datos (`QA_PIXEL`, `MTL`)
- [x] Cargar las 3 escenas y convertir TIFF→tabla (`notebooks/tiff_a_dataframe.ipynb`, 219.474 filas)
- [x] Primer análisis exploratorio de datos (`notebooks/01_eda_lst_sevilla.ipynb`)
- [x] Pipeline de limpieza reproducible y capa silver (`src/pipeline.py`, `data/silver/`)
- [ ] Primer prototipo del MVP
- [ ] Definir el objetivo numérico del criterio de éxito

## Licencia

Este proyecto se distribuye bajo licencia MIT.

> Los datos de terceros (USGS/Landsat, AEMET, Copernicus, portales municipales, etc.) tienen sus propias condiciones de reutilización. Solo se suben muestras cuando su licencia y contenido lo permiten; en caso contrario se proporcionan instrucciones de acceso y generación.

> **Datos Landsat (USGS/NASA):** de dominio público y sin restricciones de uso. Cita oficial: Earth Resources Observation and Science (EROS) Center. (2020). *Landsat 8-9 Operational Land Imager / Thermal Infrared Sensor Level-2, Collection 2* [dataset]. U.S. Geological Survey. https://doi.org/10.5066/P9OGBGM6 — detalle en [`data/notas.md`](./data/notas.md).
