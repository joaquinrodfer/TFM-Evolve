# AGENTS.md — Proyecto UHI Sevilla (TFM)

> Contexto para asistentes. Lee esto al inicio de cada sesión y sigue el
> protocolo de abajo antes de tocar nada.

## 1. Protocolo de inicio de sesión (obligatorio)

1. Leer `README.md`, `specs_TODO.md` y la última entrega en `docs/entregas/`.
2. Preguntar al usuario, antes de trabajar:
   - ¿Qué actividad toca ahora? (ver tabla de estado)
   - ¿Tienes la guía/enunciado de esa actividad? ¿La pegas o está en el repo?
   - ¿Qué debe quedar hecho y cómo se verifica?
   - ¿Alcance, rama (`feat/<slug>`) y si hay que tocar `src/` o `notebooks/`?
3. No asumir alcance ni datos; no marcar nada "hecho" sin criterio verificado.
4. Seguir las convenciones del repo (abajo).

## 2. Contexto del proyecto

- TFM: islas de calor urbanas (UHI) en **Sevilla**.
- Usuario principal: técnico municipal (urbanismo/medio ambiente).
- MVP: mapa de puntos calientes sin arbolado + ranking de zonas prioritarias.
- Fuente principal actual: LST diurna **Landsat 8/9 C2 L2** (`ST_B10`, `ST_QA`, `QA_PIXEL`, `MTL`).

## 3. Estado de actividades (actualizar al cerrar cada una)

| Act. | Tema | Estado | Doc |
|---|---|---|---|
| 1 | Python: fuentes, EDA y limpieza | ✅ hecha | `docs/entregas/01_python.md` |
| 2 | (por definir) | 🔄 en curso | `docs/entregas/02_*.md` |
| 3–8 | (por definir) | ⬜ pendiente | — |

## 4. Estructura y convenciones

- `src/` = código ejecutable por fuente (`src/<fuente>/`), p. ej. `src/lst_landsat/`, `src/aemet/`; rutas compartidas en `src/common/`. `notebooks/` = exploración que **importa `src/`** (no duplicar).
- `README.md` = **único README general** (raíz): diario de decisiones (qué / por qué / consecuencia) → **fuente de verdad**.
- Subcarpetas usan `notas.md`, no `README.md` (p. ej. `data/notas.md`, `data/silver/notas.md`).
- `data/notas.md` = justificación de fuentes y obtención del dato.
- `docs/entregas/NN_tema.md` = documento formal de cada actividad.
- Ramas `feat/<slug>` desde `DEV` (una por fuente/cambio); **no mergear sin instrucción explícita** del grupo.
- Sin rutas absolutas (`C:\Users\...`), sin credenciales, sin `.env`.

## 5. Datos y entorno

- 3 escenas `LC08_..._202034` (2023-07-04, 2024-07-22, 2025-07-09) en `data/raw/lst-landsat/<scene_id>/`, 73.158 px/escena ≈ 219.474 filas.
- AOI Sevilla, CRS **EPSG:32629**; raw en `data/raw/` (NO versionado).
- Variable de entorno `UHI_DATA_RAW` para ubicar el raw.
- Python 3.14.8; dependencias en `requirements.txt`.

## 6. Comandos clave

- `pip install -r requirements.txt`
- `python -m src.lst_landsat.pipeline`  (LST Landsat: carga → diagnóstico → limpieza → validación → silver)
- `jupyter notebook notebooks/01_eda_lst_sevilla.ipynb`

## 7. Reglas duras

- No subir raw, secretos ni `.env`; no rutas absolutas.
- LST = temperatura superficial diurna ≠ temperatura del aire (limitación fija).
- No afirmar resultados sin evidencia en notebook/pipeline.
