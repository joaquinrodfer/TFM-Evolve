# TFM Evolve

**Estado:** Actividad 2 en curso; tema por definir. La entrega de la Actividad 1 está documentada en [`docs/entregas/01_python.md`](./docs/entregas/01_python.md).

## Equipo

| Nombre | Usuario de GitHub |
|---|---|
| Vicente Navas | [@VicenteNavas](https://github.com/vicentenr8) |
| Rafa García | [@RafaGarcía](https://github.com/Rafa-Garcia-Data) |
| Joaquín Rodríguez| [@JoaquínRodríguez](https://github.com/joaquinrodfer) |

## Proyecto

Se continúa con la idea de estudiar las islas de calor urbanas y su relación con el arbolado en Sevilla. Las propuestas iniciales están en [`docs/entregas/00_ideas.md`](./docs/entregas/00_ideas.md).

## Objetivo del proyecto

Detectar y caracterizar patrones de temperatura superficial (islas de calor) en Sevilla para identificar zonas calientes y priorizar actuaciones de mitigación (vegetación, sombra, materiales). El usuario principal es el técnico municipal de urbanismo y medio ambiente.

La Actividad 1 utiliza LST diurna Landsat 8/9 Collection 2 Level-2 (`ST_B10`) de tres veranos (2023–2025). La banda térmica tiene resolución nativa aproximada de 100 m y se entrega en una rejilla de 30 m. El alcance y las limitaciones se detallan en [`docs/entregas/01_python.md`](./docs/entregas/01_python.md).

## Entrega 1 — Python (fuentes, EDA y limpieza)

Todos los elementos se enlazan desde este README, según pide la guía:

| Elemento | Enlace |
|---|---|
| Informe de la Actividad 1 | [`docs/entregas/01_python.md`](./docs/entregas/01_python.md) |
| Pipeline | [`src/`](./src/) — `python -m src.pipeline` |
| Notebooks | [`notebooks/`](./notebooks/) |
| Datos: obtención, estructura y salidas | [`data/notas.md`](./data/notas.md) |
| Fichas y evaluación de fuentes | [`docs/fichas_fuentes_islas_de_calor.md`](./docs/fichas_fuentes_islas_de_calor.md) |
| Dependencias | [`requirements.txt`](./requirements.txt) |
| Pendientes | [`specs_TODO.md`](./specs_TODO.md) |

Convención de código: `src/` contiene el pipeline de limpieza y `notebooks/` solo la exploración; los notebooks **importan** funciones de `src/` para no duplicar el mismo proceso.

## Muestra de datos y política de versionado

- Fuente: Landsat 8/9 C2 L2, bandas `ST_B10` y `ST_QA` (más `QA_PIXEL` y `MTL.txt` para las escenas seleccionadas), descargadas desde EarthExplorer (USGS).
- Muestra evaluable: 3 escenas, una por verano (04/07/2023, 22/07/2024 y 09/07/2025), sensor `LC08`, WRS-2 path/row `202034`, recortada a ~8×8 km en torno a Sevilla (UTM 29N, EPSG:32629). Cada escena da **73.158 píxeles**; total **≈219.474 filas**.
- La descarga completa inicial eran 56 escenas × 2 bandas (5,9 GB; pendiente de confirmar a qué path corresponde). **El raw no se sube a GitHub**: se conserva en local en `data/raw/<scene_id>/` y se documenta cómo obtenerlo en `data/notas.md`.
- La salida limpia se genera en `data/silver/` como CSV (principal), GeoTIFF limpio por escena y GeoJSON del AOI. El Parquet es opcional y **no se incluye** en la entrega. Original y resultado se mantienen separados.
- Granularidad de la tabla: **una fila = un píxel de la rejilla entregada de 30 m en una escena y fecha concretas** (resolución térmica efectiva ~100 m, remuestreada a 30 m por USGS). Identificador: `(scene_id, fila, col)`.
- LST es **temperatura superficial diurna**, no temperatura del aire, derivada de la medida térmica nativa ~100 m y representada en la rejilla de 30 m; esta limitación se mantiene en todas las conclusiones.

El diccionario de columnas, unidades y valores nodata está en [`data/notas.md`](./data/notas.md).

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
| 2026-12-17 | Simplificar la documentación | Reducir solapamientos entre README, checklist y notas de datos | README como entrada y registro de decisiones; `specs_TODO.md` para pendientes; detalle de datos en `data/notas.md`; se elimina la nota redundante de `data/silver/` |

## Estructura del repositorio

```text
.
├── README.md                       # Este archivo: decisiones y enlaces
├── specs_TODO.md                   # Pendientes y estado actual
├── requirements.txt                # Librerías (numpy, pandas, rasterio, matplotlib, Jupyter)
├── src/                            # Pipeline (config + carga + diagnóstico + limpieza + silver)
├── notebooks/
│   ├── tiff_a_dataframe.ipynb      # Paso 1: TIFF → tabla (ANTES, importa src/)
│   └── 01_eda_lst_sevilla.ipynb    # Paso 2: EDA (importa src/)
├── data/
│   ├── notas.md                    # Muestra, variables y generación de silver
│   ├── raw/                        # Original local, NO versionado
│   │   ├── <scene_id>/             # 4 capas por escena (ST_B10, ST_QA, QA_PIXEL, MTL)
│   │   └── raw_manifest.csv        # Tamaño y SHA-256 de los 12 ficheros (sí se versiona)
│   └── silver/                     # Salida limpia (CSV, GeoTIFFs, GeoJSON)
├── docs/
│   ├── fichas_fuentes_islas_de_calor.md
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

## Licencia

Este proyecto se distribuye bajo licencia MIT.

> Los datos de terceros (USGS/Landsat, AEMET, Copernicus, portales municipales, etc.) tienen sus propias condiciones de reutilización. Solo se suben muestras cuando su licencia y contenido lo permiten; en caso contrario se proporcionan instrucciones de acceso y generación.

> **Datos Landsat (USGS/NASA):** de dominio público y sin restricciones de uso. Cita oficial: Earth Resources Observation and Science (EROS) Center. (2020). *Landsat 8-9 Operational Land Imager / Thermal Infrared Sensor Level-2, Collection 2* [dataset]. U.S. Geological Survey. https://doi.org/10.5066/P9OGBGM6 — detalle en [`data/notas.md`](./data/notas.md).
