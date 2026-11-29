# Specs & TODO — Tarea 1 (Python: fuentes, EDA y limpieza)

**Proyecto:** Islas de calor urbanas (UHI) — Sevilla  
**Repo:** `TFM-Evolve` (rama `main`)  
**Fecha límite:** 6 de diciembre  
**Entrega en Classroom:** solo el enlace al repo completo

## Convenios del equipo

- `src/` = código ejecutable (pipeline de limpieza). `notebooks/` = exploración, correlaciones y gráficos. El notebook **importa** funciones de `src/`; no se reimplementa el proceso.
- `README.md` raíz = diario único de decisiones (qué, por qué, consecuencia) y explicación de la muestra. Hasta que se diga lo contrario, es la fuente de verdad.
- `docs/entregas/01_python.md` = documento formal de la entrega (EDA, diagnóstico, limpieza, resultados).
- `data/README.md` = **obligatorio**: justificación de las fuentes (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia y cobertura, granularidad y variables), además de la obtención de la muestra y la generación de silver. No es un fichero opcional ni se sustituye por el README raíz.
- Responsables: **[V]** Vicente Navas · **[R]** Rafa García · **[J]** Joaquín Rodríguez.
- Cada hito se cierra con un commit y marcando sus casillas. No se marca nada "hecho" sin criterio de aceptación verificado.

## Registro de decisiones ya cerradas

| Decisión | Por qué | Consecuencia |
|---|---|---|
| El GeoTIFF es raw y no se entrega | 5,9 GB no caben en GitHub; la guía prohíbe subir raw | Raw en local, gitignored; se suben instrucciones + silver pequeño |
| Tabla de 1 fila = 1 píxel para EDA y limpieza | En DS la unidad evaluable es tabular; permite histogramas, QA y validación; reutilizable en SQL | `src/` produce la tabla; el GeoTIFF es solo vista derivada |
| 3 escenas (julio 2023/2024/2025), `LC08`, path/row `201034` | Comparables entre veranos; ~235.000 filas; ejecutable en minutos | Las otras 53 escenas quedan fuera de la muestra evaluable, documentadas |
| Descargar `QA_PIXEL` + `MTL.txt` para esas 3 escenas | Máscara real de nubes/sombras/saturación y escala oficial | Se añaden 6 ficheros; `ST_QA` queda como control secundario |
| Silver = CSV principal + Parquet opcional + GeoTIFF limpio por escena | CSV legible para el profesor; Parquet para SQL; GeoTIFF para QGIS | CSV < 50 MB; si se excede, reducir bbox o priorizar Parquet |
| Recorte ~8×8 km en torno a Sevilla, UTM 30N | Muestra manejable con contraste urbano/rural | `BBOX` en `src/config.py`, documentado en README y `data/README.md` |
| `data/README.md` obligatorio para justificar las fuentes | La guía exige fichas con origen, licencia, privacidad, frecuencia/cobertura y granularidad/variables | Se crea en el Hito 1 y se completa en el Hito 5; enlazado desde el README raíz y desde `01_python.md` |

## Checklist literal del apartado 6 de la guía

- [x] Continuar en el **mismo repositorio** de la actividad 0 (`TFM-Evolve`).
- [x] Carpetas creadas: `docs/entregas/`, `src/`, `notebooks/`, `data/raw/`, `data/silver/`.
- [ ] **Enlazar desde el `README.md` raíz** todos los elementos de la entrega: `docs/entregas/01_python.md`, `src/`, `notebooks/`, `data/README.md`, `requirements.txt` y `specs_TODO.md`.
- [ ] `docs/entregas/01_python.md` contiene: idea candidata, datos necesarios, fichas de fuentes, EDA, diagnóstico, decisiones de limpieza, resultados y conclusiones, con enlaces al código y a las evidencias **[V]**.
- [ ] `src/` tiene el pipeline ejecutable con nombres claros y `notebooks/` solo la exploración; **no se duplica el mismo proceso en ambas** (el notebook importa `src/`) **[V] + [J]**.
- [ ] `data/README.md` incluye: instrucciones para obtener la muestra, descripción de las variables principales y dónde está la salida limpia o cómo generarla; `data/raw/` y `data/silver/` separan original y resultado **[R] + [J]**.
- [ ] `requirements.txt` declara las librerías y el README explica los pasos para ejecutar el pipeline **sin rutas locales** (`C:\Users\...` prohibidas) **[J]**.
- [ ] `.gitignore` actualizado con comentarios que expliquen **por qué** se ignora cada elemento al subir a GitHub **[J]**.
- [ ] Subir muestras de datos solo si la licencia y el contenido lo permiten; si los datos quedan fuera, dar instrucciones de acceso y generación **[R]**.
- [ ] Si una restricción impide reproducir, acordar vía de revisión con el profesorado antes de entregar **[R]**.
- [ ] En Classroom entregar **únicamente el enlace al repositorio completo** **[J]**.

---

## Hito 0 — Estructura y entorno **[J]**

- [x] Crear `src/`, `notebooks/`, `data/raw/`, `data/silver/` (hecho; `docs/entregas/` ya existía del repo de la actividad 0).
- [ ] Añadir a `.gitignore`: `data/raw/`, `*.TIF`, `*.tif`, `.env.example` permitido pero `.env` ignorado (ya está), `.ipynb_checkpoints/` (ya está).
- [ ] Crear `requirements.txt`: `rasterio`, `numpy`, `pandas`, `matplotlib`, `pyarrow` (opcional).
- [ ] Verificar que `pip install -r requirements.txt` funciona en Python 3.14; si falta wheel, documentar entorno 3.11/3.12.
- [ ] Crear `README.md` raíz con la plantilla de registro de decisiones (tabla fecha / decisión / por qué / consecuencia).

**Aceptación:** `git status` no muestra ningún `.TIF` trackeado; importar `rasterio`, `pandas` y `matplotlib` sin error.

## Hito 1 — Adquisición y trazabilidad de la muestra **[R]**

- [ ] Descargar `*_QA_PIXEL.TIF` y `*_MTL.txt` de las 3 escenas (12 ficheros por escena en total: 6 nuevos).
- [ ] Regenerar URLs firmadas con los endpoints ya documentados o usar EarthExplorer; actualizar `landsat_sevilla_urls.tsv`.
- [ ] Verificar que los 3 `MTL` contienen `UTM_SCALE_FACTOR` / `UTM_ADD_OFFSET` y fecha de adquisición.
- [ ] Escribir en `README.md` raíz la explicación de la muestra: origen, 3 veranos, criterio de selección, qué se sube y qué no.
- [ ] Crear `data/README.md` (**obligatorio**): consulta EarthExplorer, nombres de escena, pasos para repetir la descarga y justificación de la fuente Landsat LST en los 5 apartados (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia y cobertura, granularidad y variables).

**Aceptación:** los 12 ficheros existen en local; `data/README.md` justifica la fuente en los 5 apartados y explica cómo repetir la muestra sin rutas absolutas.

## Hito 2 — Pipeline en `src/` **[V]**

- [ ] `src/config.py`: `ESCENAS`, `BBOX`, rutas relativas configurables (variable de entorno `UHI_DATA_RAW`), constantes de escala/offset leídas del MTL.
- [ ] `src/pipeline.py` con funciones:
  - [ ] `cargar_escena(scene_id)` → arrays `ST_B10`, `ST_QA`, `QA_PIXEL` recortados con `rasterio.windows.from_bounds`, más `transform` y `crs`.
  - [ ] `construir_tabla(...)` → DataFrame con `scene_id`, `fecha`, `sensor`, `fila`, `col`, `x`, `y`, `lst_dn`, `qa_dn`, `qa_pixel`.
  - [ ] `diagnosticar(tabla)` → nulos, rangos, % nodata, % nubes, duplicados; devuelve dict de hallazgos.
  - [ ] `limpiar(tabla, hallazgos)` → columnas `lst_c`, `qa_k`, flags de bits, `valido`, `motivo_descarte`.
  - [ ] `validar(antes, despues)` → tabla before/after y aserciones de dominio.
  - [ ] `guardar_silver(...)` → CSV, Parquet opcional y GeoTIFF limpio por escena (con `nodata=-9999`, mismo `crs`/`transform`).
  - [ ] `main()` → carga → diagnóstico → limpieza → validación → guardado.
- [ ] Sin rutas absolutas, sin credenciales, sin lógica duplicable en el notebook.

**Aceptación:** `python -m src.pipeline` corre de principio a fin; genera los 3 GeoTIFF y los CSV sin intervención manual.

## Hito 3 — Reglas de limpieza y validación **[V] + [R]**

- [ ] DN = 0 → descartar (fill).
- [ ] Bits 0, 1, 2, 3, 4 de `QA_PIXEL` → descartar; bit 7 (agua) → marcar y excluir del UHI.
- [ ] `qa_k > 2 K` → descartar o marcar, con justificación del umbral tras ver el histograma.
- [ ] `lst_c` fuera de 0–70 °C → descartar; `> 60 °C` → **marcar, no borrar** (posible asfalto válido).
- [ ] Comprobar duplicados `(scene_id, fila, col)` y fechas en junio–agosto.
- [ ] Tabla before/after por escena: filas iniciales, nodata, nubes, ST_QA alto, fuera de rango, duplicados, filas finales, % conservado.

**Aceptación:** cada regla tiene un hallazgo del EDA que la justifica y aparece en `motivo_descarte`.

## Hito 4 — Notebook de EDA **[J]**

- [ ] `notebooks/01_eda_lst_sevilla.ipynb`: importa `src.pipeline`, no reimplementa la limpieza.
- [ ] Celdas: inventario de 112 ficheros, metadatos raster, estadísticos `lst_c`/`qa_k`, histograma, boxplot por verano, % nubes/nodata, mapa rápido.
- [ ] Correlaciones entre variables (LST, QA, coordenadas, flags) con explicación de qué revelan.
- [ ] Notebook ejecutado de principio a fin y guardado **con outputs**.
- [ ] Cada gráfico va acompañado de una frase: qué revela y qué decisión sugiere.

**Aceptación:** otro compañero ejecuta el notebook sin pasos manuales ocultos y ve los mismos resultados.

## Hito 5 — Documentación **[R] / [V] / [J]**

- [ ] **[R]** `README.md` raíz: registro de decisiones completo + explicación de la muestra + enlaces a código, notebook y entrega.
- [ ] **[V]** `docs/entregas/01_python.md`: alcance, continuidad con actividad 0, datos necesarios, fichas (enlace), EDA, diagnóstico, decisiones, resultados, limitaciones (LST ≠ aire, 16 días, nubosidad, solo diurna, 100 m efectivos).
- [ ] **[J]** `data/README.md` (**obligatorio**): cómo obtener la muestra, cómo generar silver y justificación de fuentes (origen/acceso, licencia y condiciones de uso, privacidad, frecuencia/cobertura, granularidad y variables); sin rutas absolutas.
- [ ] Corregir cualquier resto de "Alicante 2026 / 4 escenas" en la documentación del repo.

**Aceptación:** el README principal enlaza a `01_python.md` y a `data/README.md`; este último cubre los 5 apartados de justificación de fuentes; no queda texto de Alicante.

## Hito 6 — Cierre y entrega **[V] + [R] + [J]**

- [ ] Ejecutar pipeline y notebook desde cero en un clon limpio.
- [ ] Checklist: muestra real, acceso confirmado vs pendiente, licencia/privacidad, granularidad y frecuencia, limpieza justificada, comparación antes/después, instrucciones que funcionan.
- [ ] Checking: no hay rutas `C:\Users\...`, credenciales, `.env` ni raw en el repo.
- [ ] Comprobar enlaces internos y externos (USGS/Landsat).
- [ ] Commit final, push a `origin/main` y entrega del enlace en Classroom **[J]**.

---

## Matriz de reparto

| Hito | Vicente | Rafa | Joaquín |
|---|---|---|---|
| 0. Estructura/entorno | revisa | revisa | **responsable** |
| 1. Adquisición | revisa | **responsable** | apoya |
| 2. Pipeline `src/` | **responsable** | valida datos | revisa |
| 3. Limpieza/validación | **responsable** | **responsable** | revisa |
| 4. Notebook EDA | revisa | revisa | **responsable** |
| 5. Documentación | `01_python.md` | README raíz | `data/README.md` |
| 6. Cierre/entrega | **responsable** | **responsable** | **responsable** (publica) |

## Dependencias

`Hito 0 → Hito 1 → Hito 2 → Hito 3 → Hito 4 → Hito 5 → Hito 6`. El Hito 4 puede empezar en paralelo con el 3 una vez exista `src/pipeline.py` con `cargar_escena` y `construir_tabla`.
