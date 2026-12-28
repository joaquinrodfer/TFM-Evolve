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
| Recorte ~8×8 km en torno a Sevilla, UTM 29N (EPSG:32629) | Muestra manejable con contraste urbano/rural | `BBOX` en `src/config.py`, documentado en README y `data/notas.md` |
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

- [x] `src/config.py`: `ESCENAS`, `BBOX`, rutas relativas configurables (`UHI_DATA_RAW`), constantes QA/rangos.
- [x] `src/pipeline.py` con funciones:
  - [x] `cargar_escena(scene_id)` → arrays `ST_B10`, `ST_QA`, `QA_PIXEL` recortados con `rasterio.windows.from_bounds`, más `transform` y `crs`.
  - [x] `construir_tabla(...)` → DataFrame con `scene_id`, `fecha`, `sensor`, `fila`, `col`, `x`, `y`, `lst_dn`, `qa_dn`, `qa_pixel`, `lst_k/c`, `qa_k`.
  - [x] `diagnosticar(tabla)` → nulos, rangos, % nodata, % bits QA, duplicados; devuelve DataFrame de hallazgos.
  - [x] `limpiar(tabla, hallazgos)` → flags de bits, `valido`, `motivo_descarte`, `lst_c_alta`, `flag_qa_k_gt2`.
  - [x] `validar(antes, despues)` → tabla before/after y aserciones de dominio.
  - [x] `guardar_silver(...)` → CSV, Parquet opcional y GeoTIFF limpio por escena (`nodata=-9999`, mismo `crs`/`transform`) + GeoJSON AOI.
  - [x] `main()` → carga → diagnóstico → limpieza → validación → guardado.
- [x] Sin rutas absolutas, sin credenciales, sin lógica duplicable en el notebook.
- [x] `notebooks/tiff_a_dataframe.ipynb` refactorizado para importar `src/` (sin lógica de carga duplicada).

**Aceptación:** `python -m src.pipeline` corre de principio a fin y genera salidas en `data/silver/`.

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

- [x] Ejecutar pipeline y notebook desde cero en un clon limpio (verificado: `python -m src.pipeline` + ambos notebooks con `UHI_DATA_RAW` apuntando al raw local).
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

`Hito 0 → Hito 1 → Hito 2 → Hito 3 → Hito 4 → Hito 5 → Hito 6`. El Hito 4 puede empezar en paralelo con el 3 una vez exista `src/pipeline.py` con `cargar_escena` y `construir_tabla`.

---

## Actividad 2 — Alineación de fuentes con las 3 fechas de referencia

**Referencia:** 04/07/2023 · 22/07/2024 · 09/07/2025 (LST Landsat y AEMET).

**Reglas de trabajo acordadas:**

1. Si la fuente no tiene esos días exactos, coger la **época más cercana** y documentar la desviación en `data/notas.md` y en la ficha de la fuente.
2. Sentinel-2 (NDVI y albedo): **mejor pasada limpia de cada julio** sobre `T30STG`, descargada una sola vez y compartida por ambas ramas.
3. Cada `src/descarga_<fuente>.py` y una única carpeta de raw en `data/raw/` (la de su fuente) viven **solo en su rama `feat/fuente-*`**; `data/raw/raw_manifest.csv` (completo) y `scripts/raw_por_rama.py` son **comunes a las 10 ramas**.
4. `README.md`, `specs_TODO.md`, `data/notas.md`, `docs/estado_fuentes.md`, `docs/fichas_fuentes_islas_de_calor.md`, `data/raw/raw_manifest.csv` y `scripts/raw_por_rama.py` son **comunes e idénticos en las 10 ramas**, actualizados con todo lo hecho hasta el momento.
5. **No se mergea** ninguna rama hasta tener todas las fuentes; se trabaja desde `origin/DEV` sin push salvo instrucción.
6. **Sin credenciales en el repo**: no se crea `.env` con usuario/contraseña de CDSE; la descarga de TCD y Sentinel-2 se hace una vez desde el navegador y se coloca el fichero en `data/raw/`.

**Checklist por fuente:**

| Rama | Alineación | Verificación | Estado |
|---|---|---|---|
| `feat/fuente-lst-landsat` | 3 días exactos | 12 ficheros en `raw/lst-landsat/`; silver 212.798 filas válidas | ✅ |
| `feat/fuente-aemet` | 3 días exactos (`5783`, `5790Y`) | 8 JSON + 3 días en `raw/aemet/<YYYYMMDD>/`; hashes en manifest | ✅ (`9349bf9`) |
| `feat/fuente-ine-poblacion-renta` | Anual 2023/2024/2025 | `seccionado_{2023,2024,2025}.zip` + 2 CSV; hashes en manifest | ✅ (`789e1f6`) |
| `feat/fuente-limite-municipal-cnig` | Vigente 26/11/2026 (históricos 23/24 pendientes) | `python src/descarga_cnig.py` → 7/7 `OK` frente al manifest | ✅ (`3aa8557`, `b85317b`) |
| `feat/fuente-catastro-edificios` | Vigente 21/08/2026 | `python src/descarga_catastro.py` → ZIP + Licencia `OK` (2/2) | ✅ (`5b42d59`) |
| `feat/fuente-tcd-copernicus` | 2023 + 2024 (sin 2025) | `python src/descarga_tcd.py` → `Raw de TCD completo y verificado frente al manifest.` (2/2) | ✅ (`3479702`) |
| `feat/fuente-sentinel2-ndvi` | Mejor pasada julio 2023/2024/2025 | 3 `.SAFE` `T30STG` en `raw/sentinel2/`; `python src/descarga_sentinel2.py` → `Raw de Sentinel-2 completo y verificado frente al manifest.` (3/3) | ✅ (`3a4c3c1`) |
| `feat/fuente-albedo-sentinel2` | Misma pasada que NDVI | Reutiliza `raw/sentinel2/`; 3/3 `OK` frente al manifest de esta rama | ✅ (`fcfd7ef`) |
| `feat/fuente-imperviousness-copernicus` | 2024 (época más cercana; sin 2025) | `python src/descarga_imperviousness.py --importar <fichero>` → `OK` frente al manifest | ✅ (`5735251` bytes, 1/1 `OK`) |
| `feat/fuente-urban-atlas` | 2021 (`ES004L3_SEVILLA`, confirmada) | `python src/descarga_urban_atlas.py --importar <fichero>` → `OK` frente al manifest | ✅ (`128373220` bytes, 1/1 `OK`) |

**Aceptación común:** en las 10 ramas, `README.md`, `specs_TODO.md`, `data/notas.md`, `docs/estado_fuentes.md`, `docs/fichas_fuentes_islas_de_calor.md`, `data/raw/raw_manifest.csv` y `scripts/raw_por_rama.py` son idénticos; cada rama contiene físicamente solo su carpeta de raw y su propio script; `git status` sin raw, `.env` ni credenciales; hashes verificados con el fragmento de la sección 4 de `data/notas.md`.

### Cierre de la Actividad 2

Estado al cierre de la sesión del 27/12/2026: **10 de 10 fuentes descargadas y verificadas**. **No queda TCD 2025**: consultado OData de CDSE el 25/12/2026, `CLMS_HRLVLCC_TCD_S2025*` sobre `E29N17` devuelve 0 productos (la serie termina en 2024, que se usa como época más cercana para 2025).

- [x] **Sentinel-2 L2A — 3 ZIP, descarga única sin credenciales en el repo** (`https://browser.dataspace.copernicus.eu/`, sesión web), verificados 3/3 en ambas ramas (`feat/fuente-sentinel2-ndvi` `3a4c3c1`, `feat/fuente-albedo-sentinel2` `fcfd7ef`), fichas 9 y 10 actualizadas:
  - [x] 2023: `S2A_MSIL2A_20230730T110621_N0510_R137_T30STG_20241018T205536.SAFE.zip` · id `25cd0cc5-ee22-4913-9b6e-a005b43b788c` · 1.221.111.485 bytes · SHA-256 `736bd112bd260c31227f48bd29eb0379b78e5af2c2388255185fb19c214e997a` (reprocesado; antes `…_20240913T184310.SAFE`, 0,004409 % nubes).
  - [x] 2024: `S2B_MSIL2A_20240709T110619_N0510_R137_T30STG_20240709T124154.SAFE.zip` · id `00e2fc87-194f-4460-b2cc-708b32bacbeb` · 1.221.675.040 bytes · SHA-256 `9786089017ebec4fc937ee38cd264f5bf7c35192561cb09421a2fc74478dbdb9` · 0,003543 % nubes.
  - [x] 2025: `S2A_MSIL2A_20250731T110651_N0511_R137_T30STG_20250731T163616.SAFE.zip` · id `b4be5f67-ce0d-49a4-ae1b-d7355bce8d4e` · 1.232.958.697 bytes · SHA-256 `5616706574d2928cca810afecc20a2e71807e2d2b4ee29d672c207edbc9ddde5` · 0,002004 % nubes.
- [x] **Imperviousness Density (`feat/fuente-imperviousness-copernicus`)** — **cerrado**: tesela `E29N17` (`CLMS_NVLCC_IMD_S2024_R10m_E29N17_03035_V01_R01.zip`, 5.735.251 bytes, SHA-256 `a6afc4aa8900f2ba16c7b0598927fe5febdbbb8c77236d8f5cdbafe1525a1b9b`) descargada por WEkEO (`EO:EEA:DAT:HRL:IMP`, `year=2024` año único — un rango como `2021-2024` devuelve 0 resultados —, `resolution=10m`, `productType=Imperviousness Density`) e importada con `OK` 1/1. La tesela vecina `E28N17` devuelta por un bbox ampliado queda fuera del AOI estricto.
- [x] **Urban Atlas (`feat/fuente-urban-atlas`)** — `CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831.zip` (id OData `205cd24b-6ba1-4414-9478-eb24dd97c388`) descargado e importado con `OK` 1/1: 128.373.220 bytes (= `ContentLength` de OData), SHA-256 `71305ecccaec48979247cfb6cb5d8d0a43c4cded5ac48812b02518c45361ed36`; ZIP con `.fgb` + `.xml` ISO19115 + leyendas; licencia EEA confirmada en el XML.
- [x] **Revisión final de la Actividad 2**: re-sincronizar los ficheros comunes (incluidos `data/raw/raw_manifest.csv` y `scripts/raw_por_rama.py`) en las 10 ramas; verificar que son idénticos y que cada rama tiene físicamente solo su carpeta de raw y su script; comprobar ausencia de raw, `.env` y credenciales; push de las 10 ramas.
- [ ] **Raw local pendiente (AEMET y LST Landsat, 2/10)**: otro compañero descargará AEMET (requiere `AEMET_API_KEY` en `.env` local, sin versionar) y las 3 escenas Landsat desde EarthExplorer; una vez disponibles, ejecutar el mismo reparto por rama con `python scripts/raw_por_rama.py --cache <ruta>` y verificar hashes frente al manifest común en `feat/fuente-aemet` y `feat/fuente-lst-landsat`.
- [ ] **Merge a `DEV`**: NO hacerlo sin instrucción explícita del grupo; las 10 fuentes ya están listas.
