# Entrega 1 — Python: fuentes, EDA y limpieza

**Proyecto:** Islas de calor urbanas (UHI) — Sevilla  
**Idea candidata:** nº 3 (Actividad 0), estudio de islas de calor urbanas y su relación con el arbolado, acotado a Sevilla.  
**Continuidad:** se continúa en el mismo repositorio de la Actividad 0 (`TFM-Evolve`).

## 1. Alcance y datos necesarios

- **Objetivo:** detectar patrones de temperatura superficial (LST) diurna en Sevilla para identificar zonas calientes y orientar actuaciones de mitigación (vegetación, sombra, materiales).
- **Variable analizada (MVP):** LST diurna Landsat 8/9 Collection 2 Level-2 (`ST_B10`) + control de calidad (`ST_QA`, `QA_PIXEL`) y metadatos (`MTL.txt`).
- **Muestra evaluable:** 3 escenas, una por verano (04/07/2023, 22/07/2024, 09/07/2025), sensor `LC08`, WRS-2 path/row `202034`, recorte ~8×8 km en torno a Sevilla (BBOX lon/lat `-6.03,37.35,-5.94,37.42`, reproyectado a UTM 29N EPSG:32629).
- **Granularidad:** 1 fila = 1 píxel de la rejilla entregada de 30 m en una escena/fecha (resolución térmica nativa ~100 m, remuestreada a 30 m por USGS). Clave: `(scene_id, fila, col)`. Total: 219.474 filas (73.158 por escena).
- **Fuente:** USGS EarthExplorer, dataset `Landsat 8-9 OLI/TIRS C2 L2` (DOI en MTL). Acceso y condiciones detallados en [`../../data/notas.md`](../../data/notas.md).

## 2. Fuentes (resumen)

| Fuente | Origen/acceso | Licencia/uso | Privacidad | Frecuencia/cobertura | Variables/granularidad |
|---|---|---|---|---|---|
| Landsat 8/9 C2 L2 ST (USGS) | EarthExplorer, descarga manual (cuenta gratuita) | Dominio público USGS/NASA; sin restricciones de uso (citar DOI 10.5066/P9OGBGM6) | Sin datos personales | Revisita 16 días (8 días combinado); muestra 3 días de julio 2023-2025, AOI Sevilla | Píxel 30 m (térmica ~100 m), por escena/fecha: `ST_B10` (LST DN), `ST_QA` (incertidumbre), `QA_PIXEL` (bits), MTL (escala/offset) |

Detalle completo (5 apartados) y trazabilidad/hash: [`../../data/notas.md`](../../data/notas.md) y [`../../data/raw/raw_manifest.csv`](../../data/raw/raw_manifest.csv).

## 3. EDA (evidencia)

Notebook: [`../../notebooks/01_eda_lst_sevilla.ipynb`](../../notebooks/01_eda_lst_sevilla.ipynb) (ejecutado con outputs). Carga desde `src/` (`cargar_tabla`).

Hallazgos principales (tabla ANTES, 219.474 filas):
- **Completitud/duplicados:** 0 duplicados `(scene_id,fila,col)`, 0 `lst_dn==0` (fill), 0 `qa_dn==-9999`, 0 fechas fuera de jun-ago.
- **LST (°C) por escena:** 2023-07-04 min/med/max 32,37/45,82/56,84; 2024-07-22 32,22/45,01/59,39; 2025-07-09 34,75/49,66/68,07. 2025 es claramente más cálido.
- **Incertidumbre `qa_k`:** med/max 1,57/2,30 (2023), 1,69/2,37 (2024), 2,63/3,11 (2025); en 2025 el 100% de píxeles supera 2 K (0,33% y 0,68% en 2023/2024).
- **QA_PIXEL:** 0% fill/nube/sombra/cirro/nieve; 100% despejado; **agua 3,19/3,11/2,82%**; 1 píxel con bit cirro en 2025 (0,0014%).
- **Correlaciones (visual):** `lst_c` y `qa_k` muestran relación positiva en la escena más cálida; coordenadas capturan gradiente espacial urbano/rural (ver notebook).

Gráficos (en el notebook): histograma LST por escena, boxplot por verano, distribución de `qa_k` (con línea de referencia 2 K), mapa rápido de LST, resumen QA_PIXEL y correlaciones.

## 4. Diagnóstico de calidad (problemas detectados)

- Agua presente en el AOI (~3%): no es superficie urbana y sesgaría el UHI.
- Incertidumbre alta en 2025 (`qa_k` hasta 3,11 K, >2 K en toda la escena): limita comparabilidad directa entre veranos.
- Valores extremos de LST (>60 °C en 2024/2025, máx 68,07 °C): plausibles en superficies artificiales bajo ola de calor, pero deben marcarse.
- Sin nubes/sombras/fill en la muestra recortada, pero las reglas deben existir para reproducibilidad.
- LST superficial diurna ≠ temperatura del aire (limitación estructural).

## 5. Decisiones de limpieza (aplicadas en `src/lst_landsat/pipeline.py`)

| Regla | Hallazgo que la motiva | Acción / campo |
|---|---|---|
| `lst_dn == 0` | fill posible en Landsat | descartar (`motivo_descarte=fill_dn0`) |
| `qa_dn == -9999` | nodata de QA | descartar (`qa_nodata`) |
| Bits QA_PIXEL 0,1,2,3,4 (fill/nube dilatada/cirro/nube/sombra) | máscara oficial de calidad | descartar por bit (`qa_fill`/`nube_dilatada`/`cirro`/`nube`/`sombra_nube`) |
| Bit 7 agua | 2,8–3,2% del AOI es agua | **excluir del UHI** (descartar con `motivo_descarte=agua`, no borrar sin traza) |
| `qa_k > 3.5 K` | 2025 llega a 3,11 K; umbral 2 K eliminaría toda 2025 | descartar solo incertidumbre extrema; se conserva 2025 y se marca `flag_qa_k_gt2` (QA > 2 K) para análisis sensible |
| `lst_c` fuera de [-10, 70] °C | rango físico razonable | descartar (`lst_fuera_rango`) |
| `lst_c > 60 °C` | máx 68,07 °C en 2025 | **marcar** `lst_c_alta` (no borrar); revisar como superficie muy caliente/posible artefacto |
| Duplicados `(scene_id,fila,col)` / fechas jun-ago | integridad | aserción en validación (0 encontrados) |

Trazabilidad: cada fila lleva `valido` y `motivo_descarte`; flags de bits `qa_*`, `flag_qa_k_gt2`, `lst_c_alta`.

## 6. Resultados (antes/después)

| Escena | Fecha | Filas iniciales | Agua marcada | Descartadas | Válidas | % conservado | LST válida min/max (°C) | QA_K max válido |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| LC08_..._20230704_... | 2023-07-04 | 73.158 | 2.332 | 2.332 | 70.826 | 96,81 | 34,52 / 56,84 | 2,30 |
| LC08_..._20240722_... | 2024-07-22 | 73.158 | 2.278 | 2.278 | 70.880 | 96,89 | 33,34 / 59,39 | 2,37 |
| LC08_..._20250709_... | 2025-07-09 | 73.158 | 2.065 | 2.066 | 71.092 | 97,18 | 36,42 / 68,07 | 3,11 |

Total: 219.474 → 212.798 válidas. Descartes reales en esta muestra: agua (6.675) y 1 píxel con cirro (2025). No hubo fill, nodata ni nubes/sombras masivas en el AOI.

## 7. Salidas (capa silver)

Generadas por `python -m src.lst_landsat.pipeline` en `data/silver/`:
- `lst_sevilla_muestra.csv` (tabla completa con flags y validación).
- `lst_20230704_clean.tif`, `lst_20240722_clean.tif`, `lst_20250709_clean.tif` (LST °C, `nodata=-9999`, mismo CRS/transform).
- `lst_sevilla_bbox.geojson` (AOI, visible en GitHub).
- **Parquet — OPCIONAL, NO INCLUIDO** en esta entrega: `lst_sevilla_muestra.parquet` requiere `pyarrow` y no se genera ni se versiona; el CSV es la tabla principal.

## 8. Reproducibilidad

```bash
pip install -r requirements.txt
# Colocar los 12 ficheros en data/raw/lst-landsat/<scene_id>/ (ver data/notas.md)
python -m src.lst_landsat.pipeline
# Exploración:
jupyter notebook notebooks/01_eda_lst_sevilla.ipynb
```

Sin rutas absolutas: `UHI_DATA_RAW` permite reubicar el raw.

## 9. Limitaciones

- LST = temperatura superficial diurna, no temperatura del aire.
- Solo 3 fechas (un día de julio por año), no serie completa de verano.
- Revisita 16 días y nubosidad limitan disponibilidad (esta muestra quedó despejada).
- Resolución térmica nativa ~100 m, entregada/remuestreada a 30 m por USGS C2 L2.
- 2025 tiene incertidumbre `qa_k` alta (>2 K); se conserva con flag para no perder la escena más cálida.
- Un único AOI (Sevilla); resultados no generalizables sin ampliar muestra.
