# TFM Evolve

**Estado:** 🟢 Actividad 1 en curso — Islas de calor urbanas (UHI) en Sevilla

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
| Documento central de la entrega | [`docs/entregas/01_python.md`](./docs/entregas/01_python.md) | pendiente |
| Pipeline ejecutable | [`src/`](./src/) | en construcción |
| Exploración, correlaciones y gráficos | [`notebooks/`](./notebooks/) | pendiente |
| Obtención de la muestra, variables y silver | [`data/README.md`](./data/README.md) | creado, [enlace](https://drive.google.com/file/d/1LA6-u3soPRlRjlk791VFfnnBQiVc5Nq6/view?usp=drive_link) |
| Dependencias | [`requirements.txt`](./requirements.txt) | pendiente |
| Hitos, responsables y checklist | [`specs_TODO.md`](./specs_TODO.md) | en curso |

Convención de código: `src/` contiene el pipeline de limpieza y `notebooks/` solo la exploración; el notebook **importa** funciones de `src/` para no duplicar el mismo proceso.

## Muestra de datos y política de versionado

- Fuente: Landsat 8/9 C2 L2, bandas `ST_B10` y `ST_QA` (más `QA_PIXEL` y `MTL.txt` para las escenas seleccionadas), descargadas desde EarthExplorer (USGS).
- Muestra evaluable: 3 escenas, una por verano (04/07/2023, 22/07/2024 y 09/07/2025), sensor `LC08`, WRS-2 path/row `202034`, a recortar a ~8×8 km en torno a Sevilla (UTM 29N, EPSG:32629).
- La descarga completa inicial eran 56 escenas × 2 bandas (5,9 GB; pendiente de confirmar a qué path corresponde). **El raw no se sube a GitHub**: se conserva en local en `data/raw/landsat/<scene_id>/` y se documenta cómo obtenerlo en `data/README.md`.
- La salida limpia se genera en `data/silver/` como CSV (principal), Parquet opcional y GeoTIFF limpio por escena. Original y resultado se mantienen separados.
- Granularidad de la tabla: **una fila = un píxel de la rejilla entregada de 30 m en una escena y fecha concretas** (resolución térmica efectiva ~100 m, remuestreada a 30 m por USGS). Identificador: `(scene_id, fila, col)`.
- LST es **temperatura superficial diurna**, no temperatura del aire, derivada de la medida térmica nativa ~100 m y representada en la rejilla de 30 m; esta limitación se mantiene en todas las conclusiones.

## Registro de decisiones

| Fecha | Decisión | Por qué | Consecuencia |
|---|---|---|---|
| 2026-11-29 | Continuar en el repo de la actividad 0 | Lo pide la guía | No se crea un repo nuevo |
| 2026-11-29 | El GeoTIFF es raw y no se entrega | 5,9 GB no caben en GitHub; la guía prohíbe subir raw | `data/raw/` ignorado; se suben instrucciones + silver pequeño |
| 2026-11-29 | Tabla de 1 fila = 1 píxel para EDA y limpieza | En DS la unidad evaluable es tabular; permite histogramas, QA, validación y reutilización en SQL | `src/` produce la tabla; el GeoTIFF es vista derivada |
| 2026-11-29 | 3 escenas (julio 2023/2024/2025), `LC08`, path/row `201034` | Comparables entre veranos; ~235.000 filas; ejecutable en minutos | Otras 53 escenas fuera de la muestra evaluable, documentadas |
| 2026-11-29 | Descargar `QA_PIXEL` + `MTL.txt` para esas 3 escenas | Máscara real de nubes/sombras/saturación y escala oficial | Se añaden 6 ficheros; `ST_QA` queda como control secundario |
| 2026-11-29 | Silver = CSV principal + Parquet opcional + GeoTIFF limpio por escena | CSV legible para el profesor; Parquet para SQL; GeoTIFF para QGIS | CSV < 50 MB; si se excede, reducir bbox o priorizar Parquet |
| 2026-11-29 | Recorte ~8×8 km en torno a Sevilla, UTM 30N | Muestra manejable con contraste urbano/rural | `BBOX` en `src/config.py`, documentado aquí y en `data/README.md` |
| 2026-11-29 | `data/README.md` obligatorio para justificar fuentes | La guía pide origen, licencia, privacidad, frecuencia/cobertura y granularidad/variables | Se enlaza desde este README y desde `01_python.md` |
| 2026-11-29 | `src/` para código, `notebooks/` para exploración | Convención del equipo; la guía prohíbe duplicar el proceso | El notebook importa `src/` |
| 2026-11-29 | `.gitignore` con comentarios de por qué se ignora cada elemento | Evita subir raw, credenciales y temporales sin dejar dudas | Ver `.gitignore` |
| 2026-11-29 | ZIP de 12 ficheros compartido por Drive | 3 escenas × 4 capas (~400 MB) frente a 5,9 GB; Rafa descarga externamente los 3 `QA_PIXEL` que faltan (`MTL` ya está en local) | Enlace placeholder en `data/README.md`; `data/raw/raw_manifest.csv` con SHA-256 |
| 2026-12-01 | Descartar path/row `201034` y usar `202034` (04/07/2023, 22/07/2024, 09/07/2025); sustituye lo decidido el 29/11 | En las escenas `201034` Sevilla cae en la zona sin datos (DN = 0) | Nueva muestra y manifest; CRS EPSG:32629; ~214.000 píxeles con un recorte de 8×8 km |
| 2026-12-01 | Raw en `data/raw/landsat/<scene_id>/` | Separar fuentes y escenas sin tocar los originales | Rutas actualizadas en `data/README.md` |

## Estructura del repositorio

```text
.
├── README.md                       # Este archivo: decisiones y enlaces
├── specs_TODO.md                   # Hitos, reparto y checklist
├── requirements.txt                # Librerías
├── src/                            # Pipeline ejecutable de limpieza
├── notebooks/                      # EDA, correlaciones y gráficos
├── data/
│   ├── README.md                   # Muestra, variables y generación de silver
│   ├── raw/                        # Original local, NO versionado
│   └── silver/                     # Salida limpia versionada si la licencia lo permite
├── docs/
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

# 3. Obtener la muestra (instrucciones en data/README.md) y ejecutar el pipeline
python -m src.pipeline

# 4. Explorar los resultados
jupyter notebook notebooks/01_eda_lst_sevilla.ipynb
```

Las rutas a los datos se configuran con la variable de entorno `UHI_DATA_RAW` (o con rutas relativas); no hay rutas absolutas de ningún ordenador. Los comandos 2–4 estarán operativos cuando se cierren los hitos 0–2 de [`specs_TODO.md`](./specs_TODO.md).

## Roadmap

- [ ] Recibir feedback sobre las 3 ideas
- [x] Elegir la idea candidata para la Actividad 1 (UHI en Sevilla, LST Landsat)
- [ ] Cerrar el alcance del MVP (la selección actual es provisional)
- [ ] Preparar la estructura y el entorno del repositorio
- [ ] Verificar y ampliar las fuentes de datos (`QA_PIXEL`, `MTL`)
- [ ] Primer análisis exploratorio de datos
- [ ] Pipeline de limpieza reproducible y capa silver
- [ ] Primer prototipo del MVP
- [ ] Definir el objetivo numérico del criterio de éxito

## Licencia

Este proyecto se distribuye bajo licencia MIT.

> Los datos de terceros (USGS/Landsat, AEMET, Copernicus, portales municipales, etc.) tienen sus propias condiciones de reutilización. Solo se suben muestras cuando su licencia y contenido lo permiten; en caso contrario se proporcionan instrucciones de acceso y generación.
