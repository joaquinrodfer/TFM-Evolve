# Specs & TODO — Tarea 1 (Python: fuentes, EDA y limpieza)

**Proyecto:** Islas de calor urbanas (UHI) — Sevilla  
**Repo:** `TFM-Evolve` (rama `main`)  
**Fecha límite:** 13 de diciembre  
**Entrega en Classroom:** solo el enlace al repo completo

## Convenios del equipo

- `src/` = código ejecutable (pipeline de limpieza). `notebooks/` = exploración, correlaciones y gráficos. El notebook **importa** funciones de `src/`; no se reimplementa el proceso.
- `README.md` raíz = diario único de decisiones (qué, por qué, consecuencia) y explicación de la muestra. Hasta que se diga lo contrario, es la fuente de verdad.
- `docs/entregas/01_python.md` = documento formal de la entrega (EDA, diagnóstico, limpieza, resultados).
- `data/README.md` = **obligatorio**: justificación de las fuentes (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia y cobertura, granularidad y variables), además de la obtención de la muestra y la generación de silver. No es un fichero opcional ni se sustituye por el README raíz.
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
| Recorte ~8×8 km en torno a Sevilla, UTM 29N (EPSG:32629) | Muestra manejable con contraste urbano/rural | `BBOX` en `src/config.py`, documentado en README y `data/README.md` |
| `data/README.md` obligatorio para justificar las fuentes | La guía exige fichas con origen, licencia, privacidad, frecuencia/cobertura y granularidad/variables | Creado en el Hito 1; enlazado desde el README raíz y desde `01_python.md` |
| ZIP con 12 ficheros compartido por Drive | 3 escenas × 4 capas (~335 MB) | Enlace en `data/README.md`; `data/raw/raw_manifest.csv` con SHA-256 para garantizar que todos tienen los mismos bytes |

## Checklist literal del apartado 6 de la guía

- [x] Continuar en el **mismo repositorio** de la actividad 0 (`TFM-Evolve`).
- [x] Carpetas creadas: `docs/entregas/`, `src/`, `notebooks/`, `data/raw/`, `data/silver/`.
- [x] **Enlazar desde el `README.md` raíz** todos los elementos de la entrega: `docs/entregas/01_python.md`, `src/`, `notebooks/`, `data/README.md`, `requirements.txt` y `specs_TODO.md` (los ficheros aún pendientes figuran como "pendiente" en la tabla).
- [ ] `docs/entregas/01_python.md` contiene: idea candidata, datos necesarios, fichas de fuentes, EDA, diagnóstico, decisiones de limpieza, resultados y conclusiones, con enlaces al código y a las evidencias.
- [ ] `src/` tiene el pipeline ejecutable con nombres claros y `notebooks/` solo la exploración; **no se duplica el mismo proceso en ambas** (el notebook importa `src/`).
- [x] `data/README.md` incluye: instrucciones para obtener la muestra, descripción de las variables principales y dónde está la salida limpia o cómo generarla; `data/raw/` y `data/silver/` separan original y resultado.
- [x] `requirements.txt` declara las librerías y el README explica los pasos para ejecutar el pipeline **sin rutas locales** (`C:\Users\...` prohibidas).
- [x] `.gitignore` actualizado con comentarios que expliquen **por qué** se ignora cada elemento al subir a GitHub.
- [ ] Subir muestras de datos solo si la licencia y el contenido lo permiten; si los datos quedan fuera, dar instrucciones de acceso y generación.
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
- [x] Preparar `lst_sevilla_3escenas.zip` con los 12 ficheros nuevos y subirlo a Drive del grupo; sustituir `<PEGAR_ENLACE_DRIVE_UNIVERSIDAD>` en `data/README.md` por el enlace real.
- [x] Completar `data/raw/raw_manifest.csv` con `bytes` y `sha256` reales de los 12 ficheros.
- [x] Verificar que los 3 `MTL` contienen `TEMPERATURE_MULT_BAND_ST_B10` / `TEMPERATURE_ADD_BAND_ST_B10` y fecha de adquisición.
- [x] Escribir en `README.md` raíz la explicación de la muestra: origen, 3 veranos, criterio de selección, qué se sube y qué no.
- [x] Crear `data/README.md` (**obligatorio**): consulta EarthExplorer, nombres de escena, pasos para repetir la descarga, ZIP por Drive y justificación de la fuente Landsat LST en los 5 apartados.

**Aceptación:** los 12 ficheros existen en local; el ZIP y su enlace están disponibles para los tres compañeros; el manifest tiene los 12 hashes; `data/README.md` justifica la fuente y no usa rutas absolutas.

## Hito 2 — Pipeline en `src/`

- [x] `src/config.py`: `ESCENAS`, `BBOX`, rutas relativas configurables (variable de entorno `UHI_DATA_RAW`), constantes de escala/offset leídas del MTL.
- [ ] `src/pipeline.py` con funciones:
  - [x] `cargar_escena(scene_id)` → arrays `ST_B10`, `ST_QA`, `QA_PIXEL` recortados con `rasterio.windows.from_bounds`, más `transform` y `crs`.
  - [x] `construir_tabla(...)` → DataFrame con `scene_id`, `fecha`, `sensor`, `fila`, `col`, `x`, `y`, `lst_dn`, `qa_dn`, `qa_pixel`.
  - [ ] `diagnosticar(tabla)` → nulos, rangos, % nodata, % nubes, duplicados; devuelve dict de hallazgos.
  - [ ] `limpiar(tabla, hallazgos)` → columnas `lst_c`, `qa_k`, flags de bits, `valido`, `motivo_descarte`.
  - [ ] `validar(antes, despues)` → tabla before/after y aserciones de dominio.
  - [ ] `guardar_silver(...)` → CSV, Parquet opcional y GeoTIFF limpio por escena (con `nodata=-9999`, mismo `crs`/`transform`).
  - [ ] `main()` → carga → diagnóstico → limpieza → validación → guardado.
- [ ] Sin rutas absolutas, sin credenciales, sin lógica duplicable en el notebook.
- [ ] Refactorizar a `src/` la lógica ya validada en `notebooks/tiff_a_dataframe.ipynb` (cargar las 3 escenas, leer escala/offset del `MTL`, reproyectar el `BBOX` lon/lat a UTM 29N, construir la tabla de ≈219.474 filas). Hoy esa lógica **vive en el notebook** y debe pasar a `src/pipeline.py`; el notebook quedará solo con llamadas a `src/`.

**Aceptación:** `python -m src.pipeline` corre de principio a fin; genera los 3 GeoTIFF y los CSV sin intervención manual; el notebook importa `src/` en lugar de reimplementar la carga.

## Hito 3 — Reglas de limpieza y validación

- [ ] DN = 0 → descartar (fill).
- [ ] Bits 0, 1, 2, 3, 4 de `QA_PIXEL` → descartar; bit 7 (agua) → marcar y excluir del UHI.
- [ ] `qa_k`: umbral y tratamiento **por decidir tras el EDA** (en 2025 todos los píxeles de la zona revisada superan 2 K).
- [ ] `lst_c`: rango válido y tratamiento de valores altos **por decidir tras el EDA** (hay valores de más de 60 °C; marcar antes que borrar).
- [ ] Comprobar duplicados `(scene_id, fila, col)` y fechas en junio–agosto.
- [ ] Tabla before/after por escena: filas iniciales, nodata, nubes, ST_QA alto, fuera de rango, duplicados, filas finales, % conservado.

**Aceptación:** cada regla tiene un hallazgo del EDA que la justifica y aparece en `motivo_descarte`.

## Hito 4 — Notebook de EDA

- [x] `notebooks/tiff_a_dataframe.ipynb` (Paso 1 — TIFF→tabla "ANTES"): carga las 3 escenas, lee escala/offset del `MTL`, reproyecta el `BBOX` a UTM 29N y construye la tabla (73.158 px/escena, ≈219.474 filas) con estadísticos por verano. **Aún no importa `src/`**; falta refactorizarlo (deuda del Hito 2).
- [x] `notebooks/01_eda_lst_sevilla.ipynb`: importa `src.pipeline`, no reimplementa la carga ni la limpieza.
- [x] Celdas: inventario de 12 ficheros, metadatos raster, estadísticos `lst_c`/`qa_k`, histograma, boxplot por verano, % nubes/nodata, mapa rápido.
- [x] Correlaciones entre variables (LST, QA, coordenadas, flags) con explicación de qué revelan.
- [x] Notebook ejecutado de principio a fin y guardado **con outputs**.
- [x] Cada gráfico va acompañado de una frase: qué revela y qué decisión sugiere.

**Aceptación:** otro compañero ejecuta el notebook sin pasos manuales ocultos y ve los mismos resultados.

## Hito 5 — Documentación

- [ ] `README.md` raíz: registro de decisiones completo + explicación de la muestra + enlaces a código, notebook y entrega.
- [ ] `docs/entregas/01_python.md`: alcance, continuidad con actividad 0, datos necesarios, fichas (enlace), EDA, diagnóstico, decisiones, resultados, limitaciones (LST ≠ aire, 16 días, nubosidad, solo diurna, 100 m efectivos).
- [x] `data/README.md` (**obligatorio**): cómo obtener la muestra, cómo generar silver y justificación de fuentes (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia/cobertura, granularidad y variables); sin rutas absolutas.
- [ ] Corregir cualquier resto de "Alicante 2026 / 4 escenas" en la documentación del repo.

**Aceptación:** el README principal enlaza a `01_python.md` y a `data/README.md`; este último cubre los 5 apartados de justificación de fuentes; no queda texto de Alicante.

## Hito 6 — Cierre y entrega

- [ ] Ejecutar pipeline y notebook desde cero en un clon limpio.
- [ ] Checklist: muestra real, acceso confirmado vs pendiente, licencia/privacidad, granularidad y frecuencia, limpieza justificada, comparación antes/después, instrucciones que funcionan.
- [ ] Checking: no hay rutas `C:\Users\...`, credenciales, `.env` ni raw en el repo.
- [ ] Comprobar enlaces internos y externos (USGS/Landsat).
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
| 5. Documentación | `01_python.md` | README raíz | `data/README.md` |
| 6. Cierre/entrega | **responsable** | **responsable** | **responsable** (publica) |

## Dependencias

`Hito 0 → Hito 1 → Hito 2 → Hito 3 → Hito 4 → Hito 5 → Hito 6`. El Hito 4 puede empezar en paralelo con el 3 una vez exista `src/pipeline.py` con `cargar_escena` y `construir_tabla`.
