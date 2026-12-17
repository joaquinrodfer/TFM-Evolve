# Specs & TODO — Tarea 1 (Python: fuentes, EDA y limpieza)

**Proyecto:** Islas de calor urbanas (UHI) — Sevilla  
**Repo:** `TFM-Evolve` (rama `main`)  
**Fecha límite:** 13 de diciembre  
**Entrega en Classroom:** solo el enlace al repo completo

## Convenios del equipo

- `src/` = código ejecutable (pipeline de limpieza). `notebooks/` = exploración, correlaciones y gráficos. El notebook **importa** funciones de `src/`; no se reimplementa el proceso.
- `README.md` raíz = diario único de decisiones (qué, por qué, consecuencia) y explicación de la muestra. Hasta que se diga lo contrario, es la fuente de verdad.
- `docs/entregas/01_python.md` = documento formal de la entrega (EDA, diagnóstico, limpieza, resultados).
- `data/notas.md` = **obligatorio**: justificación de las fuentes (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia y cobertura, granularidad y variables), además de la obtención de la muestra y la generación de silver. No es un fichero opcional ni se sustituye por el README raíz.
- Ramas: cada feature nueva sale de `DEV` como `feat/<slug>` (minúsculas y guiones). La integración en `DEV` y el merge a `main` los ordena el responsable del repositorio y requieren **aprobación del grupo entero**; no se mergea sin instrucción explícita.
- Cada hito se cierra con un commit y marcando sus casillas. No se marca nada "hecho" sin criterio de aceptación verificado.

## Registro de decisiones ya cerradas

| Decisión | Por qué | Consecuencia |
|---|---|---|
| El GeoTIFF es raw y no se entrega | 5,9 GB no caben en GitHub; la guía prohíbe subir raw | Raw en local, gitignored; se suben instrucciones + silver pequeño |
| Tabla de 1 fila = 1 píxel para EDA y limpieza | En DS la unidad evaluable es tabular; permite histogramas, QA y validación; reutilizable en SQL | `src/` produce la tabla; el GeoTIFF es solo vista derivada |
| 3 escenas (04/07/2023, 22/07/2024, 09/07/2025), `LC08`, path/row `202034` | `201034` no cubre Sevilla (DN = 0); un día de julio por verano | 73.158 filas por escena, ≈219.474 en total con 8×8 km; ejecutable en minutos |
| Descargar `ST_B10`, `ST_QA`, `QA_PIXEL` y `MTL.txt` para las 3 escenas | Máscara real de nubes y sombras, y escala oficial | 12 ficheros en local; `ST_QA` queda como control secundario |
| Silver = CSV principal + Parquet opcional + GeoTIFF limpio por escena | CSV legible para el profesor; Parquet para SQL; GeoTIFF para QGIS | CSV < 50 MB; si se excede, reducir bbox o priorizar Parquet |
| Recorte ~8×8 km en torno a Sevilla, UTM 29N (EPSG:32629) | Muestra manejable con contraste urbano/rural | `BBOX` en `src/lst_landsat/config.py`, documentado en README y `data/notas.md` |
| `data/notas.md` obligatorio para justificar las fuentes | La guía exige fichas con origen, licencia, privacidad, frecuencia/cobertura y granularidad/variables | Creado en el Hito 1; enlazado desde el README raíz y desde `01_python.md` |
| ZIP con 12 ficheros compartido por Drive | 3 escenas × 4 capas (~335 MB) | Enlace en `data/notas.md`; `data/raw/raw_manifest.csv` con SHA-256 para garantizar que todos tienen los mismos bytes |
| Agua (QA bit 7) excluida del UHI; nubes/sombra/cirro/fill descartados | El agua sesga el UHI; la máscara QA_PIXEL es la referencia oficial | `motivo_descarte` trazable; 6.675 filas agua + 1 cirro descartadas en la muestra |
| `qa_k <= 3.5` como descarte extremo; `qa_k>2` y `lst_c>60` se marcan sin borrar | 2025 tiene `qa_k` 2.30–3.11 K en toda la escena (umbral 2 K la eliminaría) | Se conserva 2025 con flags `flag_qa_k_gt2`/`lst_c_alta` para análisis sensible |

## Checklist literal del apartado 6 de la guía

- [x] Continuar en el **mismo repositorio** de la actividad 0 (`TFM-Evolve`).
- [x] Carpetas creadas: `docs/entregas/`, `src/`, `notebooks/`, `data/raw/`, `data/silver/`.
- [x] **Enlazar desde el `README.md` raíz** todos los elementos de la entrega: `docs/entregas/01_python.md`, `src/`, `notebooks/`, `data/notas.md`, `requirements.txt` y `specs_TODO.md`.
- [x] `docs/entregas/01_python.md` contiene: idea candidata, datos necesarios, fichas de fuentes, EDA, diagnóstico, decisiones de limpieza, resultados y conclusiones, con enlaces al código y a las evidencias.
- [x] `src/` tiene el pipeline ejecutable con nombres claros y `notebooks/` solo la exploración; **no se duplica el mismo proceso en ambas** (el notebook importa `src/`).
- [x] `data/notas.md` incluye: instrucciones para obtener la muestra, descripción de las variables principales y dónde está la salida limpia o cómo generarla; `data/raw/` y `data/silver/` separan original y resultado.
- [x] `requirements.txt` declara las librerías y el README explica los pasos para ejecutar el pipeline **sin rutas locales** (`C:\Users\...` prohibidas).
- [x] `.gitignore` actualizado con comentarios que expliquen **por qué** se ignora cada elemento al subir a GitHub.
- [x] Muestras de datos: raw no se sube (licencia/volumen); se dan instrucciones + manifest + ZIP Drive + silver generado.
- [ ] Si una restricción impide reproducir, acordar vía de revisión con el profesorado antes de entregar.
- [ ] En Classroom entregar **únicamente el enlace al repositorio completo**.

---

## Hito 0 — Estructura y entorno

- [x] Crear `src/`, `notebooks/`, `data/raw/`, `data/silver/` (hecho; `docs/entregas/` ya existía del repo de la actividad 0).
- [x] Actualizar `.gitignore` con comentarios: `data/raw/*` (con `.gitkeep`), URLs firmadas, `.env`, temporales y archivos de sistema. **No** se ignoran los `.tif` de `data/silver/` porque son evidencia entregable.
- [x] Crear `requirements.txt`: `rasterio`, `numpy`, `pandas` + entorno Jupyter (hecho). `matplotlib` y `pyarrow` se añadirán al cerrar EDA y Parquet.
- [x] Verificar que `pip install -r requirements.txt` funciona en Python 3.14.8 (rasterio 1.5.2, pandas 3.1.2, numpy 2.5.5 importan sin error).
- [x] Crear `README.md` raíz con la plantilla de registro de decisiones (tabla fecha / decisión / por qué / consecuencia).

**Aceptación:** `git status` no muestra ningún `.TIF` trackeado; importar `rasterio`, `pandas` y `numpy` sin error (verificado en Python 3.14.8). `matplotlib` se validará al montar el EDA.

## Hito 1 — Adquisición y trazabilidad de la muestra

- [x] Descargar `ST_B10`, `ST_QA`, `QA_PIXEL` y `MTL` de las 3 escenas `202034` (01/12/2026).
- [x] Preparar `lst_sevilla_3escenas.zip` con los 12 ficheros nuevos y subirlo a Drive del grupo; sustituir `<PEGAR_ENLACE_DRIVE_UNIVERSIDAD>` en `data/notas.md` por el enlace real.
- [x] Completar `data/raw/raw_manifest.csv` con `bytes` y `sha256` reales de los 12 ficheros.
- [x] Verificar que los 3 `MTL` contienen `TEMPERATURE_MULT_BAND_ST_B10` / `TEMPERATURE_ADD_BAND_ST_B10` y fecha de adquisición.
- [x] Escribir en `README.md` raíz la explicación de la muestra: origen, 3 veranos, criterio de selección, qué se sube y qué no.
- [x] Crear `data/notas.md` (**obligatorio**): consulta EarthExplorer, nombres de escena, pasos para repetir la descarga, ZIP por Drive y justificación de la fuente Landsat LST en los 5 apartados.

**Aceptación:** los 12 ficheros existen en local; el ZIP y su enlace están disponibles para los tres compañeros; el manifest tiene los 12 hashes; `data/notas.md` justifica la fuente y no usa rutas absolutas.

## Hito 2 — Pipeline en `src/`

- [x] `src/lst_landsat/config.py`: `ESCENAS`, `BBOX`, rutas relativas configurables (`UHI_DATA_RAW`), constantes QA/rangos.
- [x] `src/lst_landsat/pipeline.py` con funciones:
  - [x] `cargar_escena(scene_id)` → arrays `ST_B10`, `ST_QA`, `QA_PIXEL` recortados con `rasterio.windows.from_bounds`, más `transform` y `crs`.
  - [x] `construir_tabla(...)` → DataFrame con `scene_id`, `fecha`, `sensor`, `fila`, `col`, `x`, `y`, `lst_dn`, `qa_dn`, `qa_pixel`, `lst_k/c`, `qa_k`.
  - [x] `diagnosticar(tabla)` → nulos, rangos, % nodata, % bits QA, duplicados; devuelve DataFrame de hallazgos.
  - [x] `limpiar(tabla, hallazgos)` → flags de bits, `valido`, `motivo_descarte`, `lst_c_alta`, `flag_qa_k_gt2`.
  - [x] `validar(antes, despues)` → tabla before/after y aserciones de dominio.
  - [x] `guardar_silver(...)` → CSV, Parquet opcional y GeoTIFF limpio por escena (`nodata=-9999`, mismo `crs`/`transform`) + GeoJSON AOI.
  - [x] `main()` → carga → diagnóstico → limpieza → validación → guardado.
- [x] Sin rutas absolutas, sin credenciales, sin lógica duplicable en el notebook.
- [x] `notebooks/tiff_a_dataframe.ipynb` refactorizado para importar `src/` (sin lógica de carga duplicada).

**Aceptación:** `python -m src.lst_landsat.pipeline` corre de principio a fin y genera salidas en `data/silver/`.

## Hito 3 — Reglas de limpieza y validación

- [x] DN = 0 → descartar (fill).
- [x] Bits 0, 1, 2, 3, 4 de `QA_PIXEL` → descartar; bit 7 (agua) → marcar y excluir del UHI.
- [x] `qa_k`: umbral extremo `> 3.5 K` descarta; `qa_k > 2 K` se marca (`flag_qa_k_gt2`) porque 2025 queda íntegramente >2 K (máx 3,11 K).
- [x] `lst_c`: rango válido `[-10, 70] °C`; `lst_c > 60 °C` se marca (`lst_c_alta`) antes de borrar (máx 68,07 °C en 2025).
- [x] Comprobar duplicados `(scene_id, fila, col)` y fechas en junio–agosto (aserciones en `validar`).
- [x] Tabla before/after por escena: filas iniciales/finales, descartes, % conservado, rango válido y QA max válido.

**Aceptación:** cada regla tiene hallazgo EDA asociado y queda en `motivo_descarte`/flags.

## Hito 4 — Notebook de EDA

- [x] `notebooks/tiff_a_dataframe.ipynb` (Paso 1 — TIFF→tabla "ANTES"): importa `src.pipeline` y construye la tabla (≈219.474 filas) sin lógica duplicada.
- [x] `notebooks/01_eda_lst_sevilla.ipynb`: importa `src.pipeline`, no reimplementa la carga ni la limpieza.
- [x] Celdas: inventario de 12 ficheros, metadatos raster, estadísticos `lst_c`/`qa_k`, histograma, boxplot por verano, % nubes/nodata, mapa rápido.
- [x] Correlaciones entre variables (LST, QA, coordenadas, flags) con explicación de qué revelan.
- [x] Notebook ejecutado de principio a fin y guardado **con outputs**.
- [x] Cada gráfico va acompañado de una frase: qué revela y qué decisión sugiere.

**Aceptación:** otro compañero ejecuta el notebook sin pasos manuales ocultos y ve los mismos resultados.

## Hito 5 — Documentación

- [x] `README.md` raíz: registro de decisiones completo + explicación de la muestra + enlaces a código, notebook y entrega.
- [x] `docs/entregas/01_python.md`: alcance, continuidad con actividad 0, datos necesarios, fichas (enlace), EDA, diagnóstico, decisiones, resultados, limitaciones (LST ≠ aire, 16 días, nubosidad, solo diurna, 100 m efectivos).
- [x] `data/notas.md` (**obligatorio**): cómo obtener la muestra, cómo generar silver y justificación de fuentes (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia/cobertura, granularidad y variables); sin rutas absolutas.
- [x] Revisada coherencia de docs principales (Sevilla/3 escenas); sin restos "Alicante 2026 / 4 escenas" en README/data/entrega/specs.

**Aceptación:** README enlaza a `01_python.md` y `data/notas.md`; justificación de fuentes completa.

## Hito 6 — Cierre y entrega

- [x] Ejecutar pipeline y notebook desde cero en un clon limpio (verificado: `python -m src.lst_landsat.pipeline` + ambos notebooks con `UHI_DATA_RAW` apuntando al raw local).
- [x] Checklist: muestra real, acceso confirmado vs pendiente, licencia/privacidad, granularidad y frecuencia, limpieza justificada, comparación antes/después, instrucciones que funcionan (verificado; Drive restringido a integrantes del proyecto).
- [x] Checking: no hay rutas `C:\Users\...`, credenciales, `.env` ni raw en el repo (verificado con `git grep`/`git ls-files`).
- [x] Comprobar enlaces internos y externos (USGS/Landsat): internos OK (15/15); USGS/DOI verificados; enlace Drive restringido a integrantes.
- [ ] Commit final, push a `origin/main` y entrega del enlace en Classroom.

---

## Matriz de reparto

| Hito | Vicente | Rafa | Joaquín |
|---|---|---|---|
| 0. Estructura/entorno | revisa | revisa | **responsable** |
| 1. Adquisición | revisa | **responsable** | **responsable** |
| 2. Pipeline `src/` | **responsable** | valida datos | revisa |
| 3. Limpieza/validación | **responsable** | **responsable** | revisa |
| 4. Notebook EDA | revisa | revisa | **responsable** |
| 5. Documentación | `01_python.md` | README raíz | `data/notas.md` |
| 6. Cierre/entrega | **responsable** | **responsable** | **responsable** (publica) |

## Dependencias

`Hito 0 → Hito 1 → Hito 2 → Hito 3 → Hito 4 → Hito 5 → Hito 6`. El Hito 4 puede empezar en paralelo con el 3 una vez exista `src/lst_landsat/pipeline.py` con `cargar_escena` y `construir_tabla`.
