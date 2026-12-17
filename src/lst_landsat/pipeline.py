"""Carga de escenas Landsat C2 L2 y conversión TIFF -> tabla."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import xy
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

from src.lst_landsat.config import (
    BBOX, BITS_DESCARTE, ESCENAS, LANDSAT_RAW_DIR, LST_C_ALTA, LST_C_MAX, LST_C_MIN,
    QA_BITS, QA_K_MAX, SILVER_DIR,
)


def leer_mtl(path_mtl):
    """Lee un MTL.txt y devuelve un dict clave -> valor."""
    mtl = {}
    for linea in Path(path_mtl).read_text(encoding="utf-8").splitlines():
        if "=" in linea:
            clave, valor = linea.split("=", 1)
            mtl[clave.strip()] = valor.strip().strip('"')
    return mtl


def cargar_escena(scene_id, bbox=BBOX, raw_dir=LANDSAT_RAW_DIR):
    """Carga y recorta ST_B10, ST_QA y QA_PIXEL de una escena.

    Devuelve un dict con los arrays recortados, transform, crs y metadatos.
    """
    scene_dir = Path(raw_dir) / scene_id
    mtl = leer_mtl(scene_dir / f"{scene_id}_MTL.txt")

    scale = float(mtl["TEMPERATURE_MULT_BAND_ST_B10"])
    offset = float(mtl["TEMPERATURE_ADD_BAND_ST_B10"])

    with rasterio.open(scene_dir / f"{scene_id}_ST_B10.TIF") as b10, \
         rasterio.open(scene_dir / f"{scene_id}_ST_QA.TIF") as qa, \
         rasterio.open(scene_dir / f"{scene_id}_QA_PIXEL.TIF") as qp:
        bounds_utm = transform_bounds("EPSG:4326", b10.crs, *bbox)
        win = (from_bounds(*bounds_utm, transform=b10.transform)
               .round_offsets().round_lengths())
        st_b10 = b10.read(1, window=win)
        st_qa = qa.read(1, window=win)
        qa_pixel = qp.read(1, window=win)
        transform = b10.window_transform(win)
        crs = b10.crs

    return {
        "scene_id": scene_id,
        "st_b10": st_b10,
        "st_qa": st_qa,
        "qa_pixel": qa_pixel,
        "transform": transform,
        "crs": crs,
        "meta": {
            "scene_id": scene_id,
            "fecha": mtl["DATE_ACQUIRED"],
            "sensor": mtl.get("SENSOR_ID", "OLI_TIRS"),
            "scale_factor": scale,
            "add_offset": offset,
            "shape": st_b10.shape,
        },
    }


def construir_tabla(scene_id, bbox=BBOX, raw_dir=LANDSAT_RAW_DIR):
    """Convierte una escena recortada al AOI en (DataFrame, meta)."""
    escena = cargar_escena(scene_id, bbox=bbox, raw_dir=raw_dir)
    st_b10 = escena["st_b10"]
    meta = escena["meta"]

    filas, cols = np.indices(st_b10.shape)
    xs, ys = xy(escena["transform"], filas.ravel(), cols.ravel())

    df = pd.DataFrame({
        "scene_id": escena["scene_id"],
        "fecha": meta["fecha"],
        "sensor": meta["sensor"],
        "fila": filas.ravel().astype("int32"),
        "col": cols.ravel().astype("int32"),
        "x": np.asarray(xs, dtype="float64"),
        "y": np.asarray(ys, dtype="float64"),
        "lst_dn": st_b10.ravel(),
        "qa_dn": escena["st_qa"].ravel(),
        "qa_pixel": escena["qa_pixel"].ravel(),
    })

    df["lst_k"] = df["lst_dn"] * meta["scale_factor"] + meta["add_offset"]
    df["lst_c"] = df["lst_k"] - 273.15
    df["qa_k"] = df["qa_dn"] * 0.01

    meta_out = {
        "scene_id": meta["scene_id"],
        "fecha": meta["fecha"],
        "sensor": meta["sensor"],
        "crs": escena["crs"],
        "transform": escena["transform"],
        "shape": meta["shape"],
        "scale_factor": meta["scale_factor"],
        "add_offset": meta["add_offset"],
    }
    return df, meta_out


def cargar_tabla(escenas=ESCENAS, bbox=BBOX, raw_dir=LANDSAT_RAW_DIR):
    """Carga varias escenas y devuelve (tabla combinada, metadatos por escena)."""
    tablas = []
    metadatos = {}
    for scene_id in escenas:
        df, meta = construir_tabla(scene_id, bbox=bbox, raw_dir=raw_dir)
        tablas.append(df)
        metadatos[scene_id] = meta
    tabla = pd.concat(tablas, ignore_index=True) if tablas else pd.DataFrame()
    return tabla, metadatos


def _bit_activo(series, bit):
    return ((series.to_numpy(dtype="uint16") >> bit) & 1).astype(bool)


def diagnosticar(tabla):
    """Calcula hallazgos de calidad por escena y globales."""
    filas = []
    for scene_id, grupo in tabla.groupby("scene_id", sort=False):
        fila = {
            "scene_id": scene_id,
            "fecha": grupo["fecha"].iloc[0],
            "filas": len(grupo),
            "duplicados": int(grupo.duplicated(["scene_id", "fila", "col"]).sum()),
            "lst_dn_fill": int((grupo["lst_dn"] == 0).sum()),
            "qa_dn_nodata": int((grupo["qa_dn"] == -9999).sum()),
            "fechas_fuera_jun_ago": int((~pd.to_datetime(grupo["fecha"]).dt.month.isin([6, 7, 8])).sum()),
            "lst_c_min": float(grupo["lst_c"].min()),
            "lst_c_max": float(grupo["lst_c"].max()),
            "qa_k_med": float(grupo["qa_k"].median()),
            "qa_k_max": float(grupo["qa_k"].max()),
            "pct_qa_k_gt2": float((grupo["qa_k"] > 2).mean() * 100),
        }
        for nombre, bit in QA_BITS.items():
            fila[f"pct_{nombre}"] = float(_bit_activo(grupo["qa_pixel"], bit).mean() * 100)
        filas.append(fila)
    return pd.DataFrame(filas)


def limpiar(tabla, hallazgos=None):
    """Aplica reglas de calidad y devuelve tabla con flags y motivo_descarte."""
    df = tabla.copy()
    for nombre, bit in QA_BITS.items():
        df[f"qa_{nombre}"] = _bit_activo(df["qa_pixel"], bit)

    motivo = pd.Series("", index=df.index, dtype=object)
    reglas = [
        ("fill_dn0", df["lst_dn"] == 0),
        ("qa_nodata", df["qa_dn"] == -9999),
        ("qa_fill", df["qa_fill"]),
        ("nube_dilatada", df["qa_nube_dilatada"]),
        ("cirro", df["qa_cirro"]),
        ("nube", df["qa_nube"]),
        ("sombra_nube", df["qa_sombra_nube"]),
        ("agua", df["qa_agua"]),
        ("qa_k_alta", df["qa_k"] > QA_K_MAX),
        ("lst_fuera_rango", (df["lst_c"] < LST_C_MIN) | (df["lst_c"] > LST_C_MAX)),
    ]
    for nombre, mascara in reglas:
        mascara = mascara.fillna(False)
        motivo = motivo.where(~(mascara & (motivo == "")), nombre)

    df["motivo_descarte"] = motivo
    df["valido"] = df["motivo_descarte"] == ""
    df["lst_c_alta"] = df["lst_c"] > LST_C_ALTA
    df["flag_qa_k_gt2"] = df["qa_k"] > 2
    return df


def validar(antes, despues):
    """Compara antes/despues y lanza aserciones de dominio."""
    comparacion = []
    for scene_id, grupo_antes in antes.groupby("scene_id", sort=False):
        grupo_despues = despues[despues["scene_id"] == scene_id]
        validos = grupo_despues[grupo_despues["valido"]]
        fila = {
            "scene_id": scene_id,
            "fecha": grupo_antes["fecha"].iloc[0],
            "filas_iniciales": len(grupo_antes),
            "fill_dn0": int((grupo_antes["lst_dn"] == 0).sum()),
            "qa_nodata": int((grupo_antes["qa_dn"] == -9999).sum()),
            "agua_marcada": int(grupo_despues["qa_agua"].sum()) if "qa_agua" in grupo_despues else 0,
            "qa_k_alta": int((grupo_despues["motivo_descarte"] == "qa_k_alta").sum()),
            "lst_fuera_rango": int((grupo_despues["motivo_descarte"] == "lst_fuera_rango").sum()),
            "descartadas": int((~grupo_despues["valido"]).sum()),
            "filas_finales_validas": int(grupo_despues["valido"].sum()),
            "pct_conservado": float(grupo_despues["valido"].mean() * 100),
            "lst_c_min_valido": float(validos["lst_c"].min()) if len(validos) else np.nan,
            "lst_c_max_valido": float(validos["lst_c"].max()) if len(validos) else np.nan,
            "qa_k_max_valido": float(validos["qa_k"].max()) if len(validos) else np.nan,
        }
        comparacion.append(fila)
    comparacion = pd.DataFrame(comparacion)

    assert despues.duplicated(["scene_id", "fila", "col"]).sum() == 0
    assert despues["scene_id"].notna().all()
    assert pd.to_datetime(despues["fecha"]).dt.month.isin([6, 7, 8]).all()
    assert despues["motivo_descarte"].notna().all()
    validos = despues[despues["valido"]]
    if len(validos):
        assert (validos["lst_dn"] != 0).all()
        assert (validos["qa_dn"] != -9999).all()
        assert (validos["lst_c"].between(LST_C_MIN, LST_C_MAX)).all()
        assert (validos["qa_k"] <= QA_K_MAX).all()
        for nombre in BITS_DESCARTE + ["agua"]:
            assert (~validos[f"qa_{nombre}"]).all()
    return comparacion


def _geojson_geometria(bbox):
    oeste, sur, este, norte = bbox
    return {
        "type": "Polygon",
        "coordinates": [[[oeste, sur], [este, sur], [este, norte], [oeste, norte], [oeste, sur]]],
    }


def exportar_geojson(tabla, bbox=BBOX, silver_dir=SILVER_DIR, nombre="lst_sevilla_bbox.geojson"):
    """Exporta el AOI como GeoJSON para visualización en GitHub."""
    silver_dir = Path(silver_dir)
    silver_dir.mkdir(parents=True, exist_ok=True)
    escena = tabla["scene_id"].iloc[0] if len(tabla) else None
    geojson = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {
                "nombre": "AOI Sevilla LST",
                "scene_id_ejemplo": escena,
                "crs": "EPSG:4326",
                "bbox": list(bbox),
            },
            "geometry": _geojson_geometria(bbox),
        }],
    }
    ruta = silver_dir / nombre
    ruta.write_text(json.dumps(geojson, indent=2), encoding="utf-8")
    return ruta


def guardar_silver(tabla_limpia, metadatos, silver_dir=SILVER_DIR, bbox=BBOX):
    """Guarda CSV, Parquet opcional y GeoTIFF limpio por escena."""
    silver_dir = Path(silver_dir)
    silver_dir.mkdir(parents=True, exist_ok=True)

    csv_path = silver_dir / "lst_sevilla_muestra.csv"
    tabla_limpia.to_csv(csv_path, index=False)

    parquet_path = silver_dir / "lst_sevilla_muestra.parquet"
    parquet_guardado = False
    try:
        tabla_limpia.to_parquet(parquet_path, index=False)
        parquet_guardado = True
    except Exception:
        parquet_path = None

    rutas_tif = []
    for scene_id, meta in metadatos.items():
        grupo = tabla_limpia[tabla_limpia["scene_id"] == scene_id]
        alto, ancho = meta["shape"]
        grid = np.full((alto, ancho), -9999.0, dtype="float32")
        validos = grupo[grupo["valido"]]
        grid[validos["fila"].to_numpy(), validos["col"].to_numpy()] = validos["lst_c"].to_numpy(dtype="float32")

        fecha = str(meta["fecha"]).replace("-", "")
        ruta = silver_dir / f"lst_{fecha}_clean.tif"
        profile = {
            "driver": "GTiff",
            "height": alto,
            "width": ancho,
            "count": 1,
            "dtype": "float32",
            "crs": meta["crs"],
            "transform": meta["transform"],
            "nodata": -9999.0,
            "compress": "lzw",
        }
        with rasterio.open(ruta, "w", **profile) as dst:
            dst.write(grid, 1)
        rutas_tif.append(ruta)

    geojson_path = exportar_geojson(tabla_limpia, bbox=bbox, silver_dir=silver_dir)
    return {"csv": csv_path, "parquet": parquet_path if parquet_guardado else None, "geotiff": rutas_tif, "geojson": geojson_path}


def main():
    tabla, metadatos = cargar_tabla()
    hallazgos = diagnosticar(tabla)
    tabla_limpia = limpiar(tabla, hallazgos)
    comparacion = validar(tabla, tabla_limpia)
    salidas = guardar_silver(tabla_limpia, metadatos)

    print("=== HALLAZGOS (por escena) ===")
    print(hallazgos.to_string(index=False))
    print("\n=== BEFORE/AFTER (por escena) ===")
    print(comparacion.to_string(index=False))
    print("\n=== SALIDAS ===")
    for clave, valor in salidas.items():
        if isinstance(valor, list):
            for item in valor:
                print(f"{clave}: {item}")
        else:
            print(f"{clave}: {valor}")
    return tabla_limpia, hallazgos, comparacion, salidas


if __name__ == "__main__":
    main()
