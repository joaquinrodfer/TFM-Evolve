# Fichas de fuentes de datos (Islas de calor urbanas en Sevilla)

Una ficha por fuente utilizada o propuesta. Las fuentes cuyo acceso no se ha confirmado figuran como **pendiente** en *Origen y acceso*; la licencia que aún no se ha verificado en la página del producto se indica en *Condiciones de uso*.

## Resumen

| # | Fuente | Uso en el producto | Muestra real | Acceso |
|---|---|---|---|---|
| 1 | Landsat 8/9 C2 L2 (USGS) | LST diurna | Sí | Confirmado (01/12/2026) |
| 2 | Límite municipal (CNIG) | AOI de Sevilla | Sí (descargado, sin procesar) | Confirmado (06/12/2026) |
| 3 | Tree Cover Density (Copernicus) | Arbolado | Sí (descargado, sin procesar) | Confirmado (06/12/2026) |
| 4 | INE: población y renta por sección censal | Vulnerabilidad | Sí (descargado, sin procesar) | Confirmado (06/12/2026) |
| 5 | AEMET OpenData | Temperatura del aire | Sí (descargado, sin procesar) | Confirmado (10/12/2026) |
| 6 | Imperviousness Density (Copernicus) | Sellado del suelo | No | No probado (ampliación) |
| 7 | Urban Atlas (Copernicus) | Uso del suelo | No | No probado (ampliación) |
| 8 | Catastro INSPIRE | Edificios | No | No probado (ampliación) |
| 9 | Sentinel-2 L2A | NDVI | No | No probado (ampliación) |
| 10 | Albedo derivado de Sentinel-2 | Reflectividad de superficies | No | No probado (ampliación) |
| 11 | MODIS MOD11A1/MYD11A1 | LST a 1 km | No | No probado (descartada) |
| 12 | ECOSTRESS ECO_L2T_LSTE | LST a 70 m | No | No probado (descartada) |

---

## 1. LST diurna (Landsat 8/9 Collection 2 Level-2, USGS)

- **Origen y acceso.** USGS/NASA, dataset `Landsat 8-9 OLI/TIRS C2 L2`, vía [EarthExplorer](https://earthexplorer.usgs.gov/) (cuenta gratuita). Descarga manual con *Select Files* de `ST_B10`, `ST_QA`, `QA_PIXEL` y `MTL.txt` (GeoTIFF y texto). Fecha de acceso: 01/12/2026. Pasos y hashes SHA-256 de los 12 ficheros: [`data/notas.md`](../data/notas.md) y [`raw_manifest.csv`](../data/raw/raw_manifest.csv).
- **Condiciones de uso.** Dominio público: USGS indica que los datos Landsat son un registro oficial del USGS en el dominio público, que no se requiere permiso de uso y que no hay restricciones para usarlos o redistribuirlos ([restricciones de uso y redistribución](https://www.usgs.gov/faqs/are-there-any-restrictions-use-or-redistribution-landsat-data), [dominio público en la nube](https://www.usgs.gov/faqs/are-landsat-data-cloud-still-considered-be-within-public-domain), [cita de datos del EROS](https://www.usgs.gov/centers/eros/data-citation); páginas leídas el 06/12/2026). Permite uso, transformación, redistribución y publicación de muestras. Pide, sin exigirlo, citar la fuente con una línea del tipo "(nombre del producto) courtesy of the U.S. Geological Survey". El raw no se sube por tamaño (más de 100 MB por banda en GitHub), no por licencia.
- **Protección y privacidad.** Imágenes de superficie, sin datos personales. Credenciales y URLs firmadas fuera del repo.
- **Frecuencia y cobertura.** Revisita de 16 días por satélite (~8 combinando Landsat 8 y 9); global; Landsat 8 desde 2013. Muestra: 04/07/2023, 22/07/2024 y 09/07/2025, path 202 / row 034, adquisición a las 11:02 UTC. Sirve para comparar veranos, no para series diarias.
- **Granularidad y variables.** Fila = un píxel de 30 m en una escena y fecha; identificador `(scene_id, fila, col)`; CRS EPSG:32629. `ST_B10`: LST en DN `uint16` (sin dato = 0), `K = DN·0,00341802 + 149,0`. `ST_QA`: incertidumbre `int16` (sin dato = −9999), `K = DN·0,01`. `QA_PIXEL`: bits de relleno, nube, sombra, cirro, nieve y agua. La banda térmica nativa es de 100 m, remuestreada a 30 m. LST no es temperatura del aire.

## 2. Límite municipal (CNIG / IGN)

- **Origen y acceso.** Base de Datos de Divisiones Administrativas de España (BDDAE), producto "Límites municipales, provinciales y autonómicos" del [Centro de Descargas del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos). Descarga manual del Shapefile "Límites y Unidades Administrativas Actuales" (157 MB, versión del 28/07/2026), en `data/raw/cnig/`. Fecha de acceso: 06/12/2026. Capa usada: `recintos_municipales_inspire_peninbal_etrs89` (8.132 municipios). El zip incluye también líneas límite, Canarias (WGS84), un `Leeme` y los metadatos XML.
- **Condiciones de uso.** Licencia de uso de la Orden FOM/2807/2015, compatible con CC BY 4.0, con obligación de reconocer la autoría ([página del producto](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos), apartado "Licencia y reconocimiento"; [condiciones del IGN](https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf)). Permite uso, transformación, redistribución y publicación de muestras con atribución. Fórmula: "CC-BY 4.0 ign.es" si no se modifica y "Obra derivada de BDLJE CC-BY 4.0 ign.es" si se genera un producto nuevo.
- **Protección y privacidad.** Límites administrativos, sin datos personales.
- **Frecuencia y cobertura.** El producto se ofrece en versión actual y en versiones históricas (2023 y 2024). Cobertura de toda España en un solo fichero, sin descarga por municipio. La geometría responde a los títulos inscritos en el Registro Central de Cartografía y tiene una incertidumbre de unos 40 m; basta para recortar un área urbana de ~8×8 km, pero el borde no es exacto.
- **Granularidad y variables.** Fila = un recinto municipal (polígono). Campos: `INSPIREID`, `COUNTRY`, `NATLEV`, `NATLEVNAME`, `NATCODE`, `NAMEUNIT`, `CODNUT1`, `CODNUT2`, `CODNUT3`, todos de texto. Sevilla: un único registro con `NAMEUNIT` = Sevilla y `NATCODE` = 34014141091 (los cinco últimos dígitos, 41091, son el código INE). CRS ETRS89 en grados (EPSG:4258), leído del `.prj`; se reproyecta al CRS del ráster.

## 3. Tree Cover Density (Copernicus HRL)

- **Origen y acceso.** Copernicus Land Monitoring Service, High Resolution Layer Tree Cover Density, capa anual de 10 m ("TCD 10m Yearly, 2018-present"). Descarga manual desde el [Copernicus Browser](https://browser.dataspace.copernicus.eu/) del Copernicus Data Space Ecosystem, con sesión iniciada en una cuenta gratuita, buscando productos sobre Sevilla y descargando la tesela. La web del propio CLMS (land.copernicus.eu) devolvió un error 503 el 06/12/2026 y no se pudo usar. Fecha de acceso: 06/12/2026 (12:10). Fichero en `data/raw/tcd/`: `CLMS_HRLVLCC_TCD_S2024_R10m_E29N17_03035_V01_R00.zip` (46,3 MB), que contiene el GeoTIFF, el XML de metadatos y las leyendas. Documentación de la capa: [Copernicus Data Space](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/clms/land-cover-and-land-use-mapping/tree-cover-and-forests/tree-cover-density/tree-cover-density/clms_vlcc_tree-cover-density_europe_10m_yearly_v1.html).
- **Condiciones de uso.** Acceso completo, abierto y gratuito según el Reglamento (UE) 1159/2013, en los términos que recoge el propio metadato del fichero descargado: citar la fuente al comunicar o distribuir los datos, no dar la impresión de respaldo oficial de la Unión, indicar claramente si los datos se han adaptado o modificado, y reconocer que los datos se produjeron "con financiación de la Unión Europea"; los datos siguen siendo propiedad de la UE. La documentación de Copernicus Data Space añade que los productos son gratuitos y utilizables para cualquier fin. Permite uso, transformación y publicación de muestras con esa atribución; una muestra modificada debe indicarlo.
- **Protección y privacidad.** Ráster de cobertura arbórea, sin datos personales.
- **Frecuencia y cobertura.** Capa anual desde 2018 (en el Browser aparecen 2023 y 2024; la descargada es 2024, con periodo de referencia 01/01/2024 a 31/12/2024). El metadato está fechado el 29/10/2025, unos diez meses después del año de referencia. Cobertura de países EEA38 en teselas de 100 por 100 km. La tesela `E29N17` contiene el centro de Sevilla y las cuatro esquinas de la caja usada para Landsat; de los 550 vértices del límite municipal del CNIG, solo 4 caen en la tesela vecina `E28N17`, por lo que basta una tesela para el AOI. Sirve al producto como capa de arbolado actualizada anualmente.
- **Granularidad y variables.** Fila = un píxel de 10 m de una rejilla de 10.000 x 10.000 píxeles, una banda `uint8`, sin valor de sin dato declarado, comprimida con LZW y con pirámides. Variable: porcentaje de cobertura de copa por píxel (0 a 100); el 0 significa sin arbolado, no ausencia de dato. Dentro de la caja de Landsat (858.402 píxeles) los valores van de 0 a 96, ninguno fuera del rango 0-100, un 90,8 % vale 0 y la media es 5,0. CRS EPSG:3035 (ETRS89-LAEA), distinto del EPSG:32629 de Landsat: hay que reproyectar y agregar de 10 m a 30 m. El metadato indica que se estima con un modelo CatBoost sobre bandas de Sentinel-2, con una exactitud temática objetivo del 90 %. Existe además una capa de confianza (`TCDCL`) que no se ha descargado.

## 4. Población y renta por sección censal (INE)

- **Origen y acceso.** [INE](https://www.ine.es/), tres descargas manuales. Fecha de acceso: 06/12/2026 (11:47 a 11:50), sin registro.
  - Renta: [tabla 31205, Indicadores de renta media y mediana](https://www.ine.es/jaxiT3/Tabla.htm?t=31205&L=0) del Atlas de distribución de renta de los hogares (serie 2015-2024, última modificación 15/10/2026), resultados por municipios, distritos y secciones censales de la provincia de Sevilla. CSV de 13 MB.
  - Demografía: [tabla 31213, Indicadores demográficos](https://www.ine.es/jaxiT3/Tabla.htm?t=31213&L=0), misma operación y provincia. CSV de 15 MB.
  - Cartografía: [Datos Abiertos, Cartografía secciones censales](https://www.ine.es/dyngs/DAB/index.htm?cid=1389), fichero `seccionado_2024.zip` (66 MB, Shapefile, seccionado del 01/01/2024).
  - Los ficheros están en `data/raw/ine/`. Se pidió solo el periodo 2024, pero ambos CSV contienen los 10 periodos (2015-2024).
- **Condiciones de uso.** Licencia general CC BY 4.0 para la información estadística: uso comercial y no comercial, transformación y redistribución, citando la fuente ([aviso legal del INE](https://ine.es/dyngs/AYU/index.htm?cid=125)). Atribución: "Fuente: Sitio web del INE: www.ine.es" o, con tratamiento, "Elaboración propia con datos extraídos del sitio web del INE: www.ine.es". Hay que indicar la fecha de última actualización y no sugerir que el INE respalda la reutilización. Solo cubre información cuya fuente original sea el INE. El pie del sitio menciona CC BY-SA 4.0 y la página de cartografía no indica licencia propia: pendiente confirmar que se aplica el aviso legal general.
- **Protección y privacidad.** Datos agregados por sección censal, sin microdatos. Hay valores ausentes en secciones concretas (ver abajo), posiblemente por protección de secreto estadístico; pendiente confirmarlo en la metodología. No hay que publicar nada que no sea agregado.
- **Frecuencia y cobertura.** Anual, 2015-2024. El periodo 2024 se publicó el 19/10/2026, unos 22 meses después del año de referencia. Descargada la provincia de Sevilla: 106 municipios, 218 distritos y 1.404 secciones. La cartografía existe para toda España (36.477 secciones en 2024).
- **Granularidad y variables.**
  - Los CSV son largos: una fila = una unidad territorial (municipio, distrito o sección), un indicador y un periodo. Columnas: `Municipios`, `Distritos`, `Secciones`, indicador, `Periodo`, `Total`. El código va dentro del texto (por ejemplo, "4109101001 Sevilla sección 01001"). Codificación UTF-8 con BOM, separador `;`, decimal con coma y miles con punto (11.297 son 11.297 euros).
  - Tabla 31205 (103.680 filas, 84.240 de sección): renta neta media por persona y por hogar, media y mediana por unidad de consumo, renta bruta media por persona y por hogar (euros). Nota del INE: la renta neta del Atlas no equivale a la de Contabilidad Nacional.
  - Tabla 31213 (120.960 filas, 98.280 de sección): edad media (años), % menores de 18, % de 65 y más, tamaño medio del hogar, % de hogares unipersonales, población y % de población española.
  - Valores ausentes: 4.338 filas de 31205 (2.700 vacías y 1.638 con ".") y 4.782 de 31213 (3.150 y 1.632). El significado de "." y de la celda vacía queda por aclarar con la metodología.
  - Cartografía: `SECC_CE_20240101`, polígonos con `CUSEC` (10 dígitos), `CUMUN`, `CDIS`, `CSEC`, `CPRO`, `NMUN` y otros; ETRS89 UTM huso 30N, que hay que reproyectar al CRS de Landsat (huso 29N). Se une a los CSV por `CUSEC`.
  - Compatibilidad: el municipio de Sevilla (41091) tiene 542 secciones en el Atlas y 521 en el seccionado de 2024. Las 21 que faltan en la cartografía deberían ser secciones de años anteriores sin polígono en 2024. En toda la provincia son 35 (1.404 frente a 1.369). En 2024, 20 de las 542 secciones de Sevilla no tienen renta neta por persona, lo que encaja con esa diferencia; hay que comprobarlo.

## 5. Temperatura del aire (AEMET OpenData)

- **Origen y acceso.** [AEMET OpenData](https://opendata.aemet.es/centrodedescargas/inicio), API REST v2.0 (`https://opendata.aemet.es/opendata`) documentada en [opendata.aemet.es/dist](https://opendata.aemet.es/dist/index.html). Requiere una clave gratuita que llega por correo ([Obtención API Key](https://opendata.aemet.es/centrodedescargas/altaUsuario)); la entrega no fue inmediata. La clave va en la cabecera `api_key` y cada respuesta devuelve `estado`, `datos` (URL con el JSON real) y `metadatos`. Fecha de acceso: 10/12/2026. Peticiones usadas:
  - Inventario de estaciones: `/api/valores/climatologicos/inventarioestaciones/todasestaciones`.
  - Climatologías diarias: `/api/valores/climatologicos/diarios/datos/fechaini/{inicio}/fechafin/{fin}/estacion/{indicativos}`, una petición por cada julio de 2023, 2024 y 2025 con las 16 estaciones de la provincia de Sevilla.
  - Los 8 ficheros JSON (datos y metadatos) están en `data/raw/aemet/`, sin transformar, en codificación ISO-8859-15.
- **Condiciones de uso.** Cesión gratuita y no exclusiva con reproducción, distribución, comunicación pública y transformación, comercial y no comercial ([nota legal](https://www.aemet.es/es/nota_legal), noviembre de 2016). Los metadatos de cada descarga lo repiten: "Autorizado el uso de la información y su reproducción citando a AEMET como autora de la misma". Atribución: "© AEMET" o "Fuente: AEMET"; no desnaturalizar la información ni sugerir respaldo de AEMET. No cita ninguna licencia Creative Commons. La clave no se sube al repositorio.
- **Protección y privacidad.** Observaciones meteorológicas de estaciones, sin datos personales.
- **Frecuencia y cobertura.** Dato diario, publicado según sus metadatos con un retraso de 4 días. Muestra: julio de 2023, 2024 y 2025, 1.447 filas de 16 estaciones (496 en 2023, 455 en 2024 y 496 en 2025; 2024 está incompleto). El inventario tiene 926 estaciones en España. Cerca de la ciudad están Sevilla Aeropuerto (`5783`), Sevilla Tablada (`5790Y`) y Tomares (`5788X`, fuera del municipio); las dos primeras tienen temperatura máxima los 31 días de los tres julios. Tomares no tiene fila el 22/07/2024, una de las fechas de Landsat. El servicio de observación convencional solo da las últimas 12 horas y no sirve para veranos pasados.
- **Granularidad y variables.**
  - Una fila = un día en una estación; identificador `(indicativo, fecha)`, sin duplicados en la muestra.
  - Variables principales: `tmed`, `tmin` y `tmax` (°C), `horatmin` y `horatmax` (UTC), `prec` (mm), `hrMedia`, `hrMax` y `hrMin` (%), `velmedia` y `racha` (m/s), `sol` (horas), `presMax` y `presMin` (hPa).
  - Formato: todos los valores llegan como texto, con coma decimal. Hay valores especiales: `Ip` en `prec` (menos de 0,1 mm) y `Varias` en las columnas de hora.
  - Ausentes: temperatura casi completa (3 filas sin `tmed` y `tmin`, 2 sin `tmax`); `sol` falta en 1.267 filas y la presión en 1.010.
  - Rangos en la muestra: `tmin` de 9,8 a 28,0 °C y `tmax` de 25,0 a 44,9 °C; ninguna fila con `tmin` mayor que `tmax`.
  - Es un dato puntual, no una malla: se asigna la estación más cercana a cada zona. Sirve para contrastar la LST con la temperatura del aire, pero son valores diarios y no corresponden a la hora de paso de Landsat (11:02 UTC).

# Fuentes de ampliación (no probadas)

Útiles para el producto, pero no necesarias para la Actividad 1. No se ha intentado descargarlas: la información procede de la documentación oficial y queda por verificar.

## 6. Imperviousness Density (Copernicus HRL)

- **Origen y acceso.** [WEkEO](https://wekeo.copernicus.eu/data?view=catalogue), dataset `EO:EEA:DAT:HRL:IMP` (`year=2024` **año único, no rango**, `resolution=10m`, `productType=Imperviousness Density`, bbox Sevilla `-6.03,37.35,-5.94,37.42` → `Request data` → Jobs → `Order` → `Download`); sesión web, sin credenciales en el repo. La web de [CLMS](https://land.copernicus.eu/en/products/high-resolution-layer-imperviousness/imperviousness-density-2024) estaba en mantenimiento el 26/12/2026 y queda como alternativa (`Download by area`). Alineación elegida: **Imperviousness Density 2024** (10 m), tesela `E29N17`, que cubre Sevilla; no hay edición 2025 y la serie 3-anual más reciente es 2024 (época más cercana a 2023–2025, desviación documentada). DOI 10 m: [10.2909/f0bcb6f0-d775-4218-bec1-13adea01ff8f](https://doi.org/10.2909/f0bcb6f0-d775-4218-bec1-13adea01ff8f). **Raw descargado y verificado** (`data/raw/imperviousness/CLMS_NVLCC_IMD_S2024_R10m_E29N17_03035_V01_R01.zip`, 5.735.251 bytes, SHA-256 `a6afc4aa8900f2ba16c7b0598927fe5febdbbb8c77236d8f5cdbafe1525a1b9b`, `OK` frente al manifest; dentro: `.tif` 10.000 × 10.000 px `uint8` LZW a 10 m EPSG:3035 + `.lyr`/`.qml`/`.sld`). WEkEO devolvió además la tesela vecina `E28N17` por un bbox de búsqueda más amplio, pero **queda fuera del AOI estricto** (x 2.800.000–2.900.000 frente a x 2.901.752–2.911.017 de Sevilla en EPSG:3035) y no se importa.
- **Condiciones de uso.** Como la ficha 3: abierto y gratuito bajo el Reglamento (UE) 1159/2013, con atribución e indicar si se ha adaptado (política EEA de reutilización, verificada en el XML de la ficha 7).
- **Protección y privacidad.** Ráster de sellado del suelo, sin datos personales.
- **Frecuencia y cobertura.** Ediciones cada 3 años (2006–2018, 2021, 2024) con capas de cambio; EEA-38 + UK, en teselas de 100 × 100 km. Para esta muestra se usa 2024 por ser la más cercana a los veranos de referencia; 2018 + capas de cambio quedan como alternativa histórica.
- **Granularidad y variables.** Fila = píxel de 10 m (agregable a 100 m); % de sellado artificial (0–100), `uint8`, CRS EPSG:3035 (reproyectar y agregar a 30 m para combinar con Landsat). Compatible con la ficha 3.

## 7. Uso del suelo (Urban Atlas, Copernicus)

- **Origen y acceso.** [CLMS](https://land.copernicus.eu/en/products/urban-atlas); descarga vectorial con EU Login. Acceso: no probado.
- **Condiciones de uso.** Sin confirmar; se espera el régimen CLMS (ficha 3).
- **Protección y privacidad.** Sin datos personales.
- **Frecuencia y cobertura.** Ediciones 2012, 2018 o posteriores; ciudades de más de 50.000 habitantes. Cobertura de Sevilla por confirmar.
- **Granularidad y variables.** Fila = polígono (mínimo 0,25 ha) con clase de uso (urbano, verde, agua).

## 8. Edificios (Catastro INSPIRE)

- **Origen y acceso.** [Servicios INSPIRE](https://www.catastro.hacienda.gob.es/webinspire/index.html): Parcela, Direcciones y Edificios por WFS y ATOM por municipios. Acceso: no probado.
- **Condiciones de uso.** [Licencia de descarga](https://www.catastro.hacienda.gob.es/pdf/ovc/licdescargaES.pdf): se autoriza el uso, incluido el comercial, de la información **transformada**; **no** el uso público ni la difusión por internet de la información original. Hay que citar a la Dirección General del Catastro y la fecha de acceso. En el repo solo irían valores derivados. Por leer el `Licencia.pdf` propio de INSPIRE.
- **Protección y privacidad.** La capa de edificios no incluye titulares; no se descargan capas con titulares.
- **Frecuencia y cobertura.** Actualización dos veces al año.
- **Granularidad y variables.** Fila = un edificio (polígono); identificador: referencia catastral. Altura y uso por confirmar.

## 9. Reflectancia y NDVI (Sentinel-2 L2A)

- **Origen y acceso.** [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/); descarga o API STAC, bandas de 10, 20 y 60 m. Acceso: no probado.
- **Condiciones de uso.** Libre, completo y abierto bajo el [aviso legal Sentinel](https://dataspace.copernicus.eu/node/10). Cita: "Contains modified Copernicus Sentinel data [año]". Por verificar la versión vigente.
- **Protección y privacidad.** Sin datos personales.
- **Frecuencia y cobertura.** Revisita de ~5 días; global; desde 2015.
- **Granularidad y variables.** Fila = píxel de 10–60 m; NDVI = (B8 − B4) / (B8 + B4). Compatible con Landsat tras remuestreo.

## 10. Albedo derivado de Sentinel-2

- **Origen y acceso.** No se descarga: se calcularía con las bandas de Sentinel-2 (ficha 9) mediante la fórmula de Liang. Acceso: no probado.
- **Condiciones de uso.** Hereda las de Sentinel-2; el derivado puede publicarse citando fuente y método.
- **Protección y privacidad.** Sin datos personales.
- **Frecuencia y cobertura.** La de Sentinel-2.
- **Granularidad y variables.** Fila = píxel de 10–30 m; albedo adimensional (0–1).

# Fuentes descartadas (no probadas)

Propuestas en el diseño inicial y descartadas para el MVP. No se ha intentado descargarlas.

## 11. LST a 1 km (MODIS MOD11A1 / MYD11A1, NASA LP DAAC)

- **Origen y acceso.** [AppEEARS](https://appeears.earthdatacloud.nasa.gov/) o Earthdata Search; cuenta Earthdata. Acceso: no probado.
- **Condiciones de uso.** Sin restricciones de reutilización ni redistribución; se pide reconocer la fuente ([política de Earthdata](https://www.earthdata.nasa.gov/learn/use-data/data-use-policy)). Por verificar en el producto.
- **Protección y privacidad.** Sin datos personales.
- **Frecuencia y cobertura.** Diaria desde 2000 (Terra) y 2002 (Aqua); global.
- **Granularidad y variables.** Fila = píxel de 1 km (`LST_Day_1km`, `LST_Night_1km`).
- **Motivo del descarte.** Resolución demasiado gruesa para distinguir barrios.

## 12. LST a 70 m (ECOSTRESS ECO_L2T_LSTE, NASA LP DAAC)

- **Origen y acceso.** [Catálogo Earthdata](https://www.earthdata.nasa.gov/data/catalog/lpcloud-eco-l2t-lste-002); LST y emisividad L2 Global 70 m V002; cuenta Earthdata. Acceso: no probado.
- **Condiciones de uso.** Compartido sin restricción bajo la guía de uso y cita de EOSDIS (según el catálogo). Por verificar.
- **Protección y privacidad.** Sin datos personales.
- **Frecuencia y cobertura.** Pasadas irregulares desde la Estación Espacial Internacional, desde 2018, a distintas horas.
- **Granularidad y variables.** Fila = píxel de ~70 m; LST y emisividad.
- **Motivo del descarte.** No garantiza una pasada limpia sobre Sevilla en las fechas de la muestra.
