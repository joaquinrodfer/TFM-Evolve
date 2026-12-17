# Notas — data/silver

Salida limpia generada por `python -m src.lst_landsat.pipeline` (`src/lst_landsat/pipeline.py`).

- `lst_sevilla_muestra.csv`: tabla por píxel/escena. Conserva todas las filas; la validez se indica con `valido` y `motivo_descarte`.
- `lst_<fecha>_clean.tif`: GeoTIFF por escena con `lst_c` solo para píxeles válidos (`nodata = -9999`).
- `lst_sevilla_bbox.geojson`: AOI.

## `motivo_descarte`

Columna añadida en `limpiar()` (`src/pipeline.py`). Vacía (`""`) si el píxel es válido; si no, contiene el **primer** motivo que aplica (en este orden):

| Motivo | Condición | Criterio |
|---|---|---|
| `fill_dn0` | `lst_dn == 0` | Sin dato en ST_B10 |
| `qa_nodata` | `qa_dn == -9999` | Sin dato en ST_QA |
| `qa_fill` | bit QA_PIXEL `fill` | Píxel no válido (fill) |
| `nube_dilatada` | bit QA_PIXEL `nube_dilatada` | Nube dilatada |
| `cirro` | bit QA_PIXEL `cirro` | Cirro |
| `nube` | bit QA_PIXEL `nube` | Nube |
| `sombra_nube` | bit QA_PIXEL `sombra_nube` | Sombra de nube |
| `agua` | bit QA_PIXEL `agua` | Agua |
| `qa_k_alta` | `qa_k > 3.5` | Incertidumbre LST alta (`QA_K_MAX`) |
| `lst_fuera_rango` | `lst_c < -10` o `lst_c > 70` | LST fuera de rango físico plausible (`LST_C_MIN`/`LST_C_MAX`) |

`valido = (motivo_descarte == "")`. Los umbrales y bits QA se definen en `src/config.py`.
