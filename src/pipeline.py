"""Carga de escenas Landsat C2 L2 y conversión TIFF -> tabla."""
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import xy
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

from .config import BBOX, ESCENAS, RAW_DIR


def leer_mtl(path_mtl):
    """Lee un MTL.txt y devuelve un dict clave -> valor."""
    mtl = {}
    for linea in Path(path_mtl).read_text(encoding="utf-8").splitlines():
        if "=" in linea:
            clave, valor = linea.split("=", 1)
            mtl[clave.strip()] = valor.strip().strip('"')
    return mtl


def cargar_escena(scene_id, bbox=BBOX, raw_dir=RAW_DIR):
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


def construir_tabla(scene_id, bbox=BBOX, raw_dir=RAW_DIR):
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

    meta = {
        "scene_id": meta["scene_id"],
        "fecha": meta["fecha"],
        "sensor": meta["sensor"],
        "crs": escena["crs"],
        "transform": escena["transform"],
        "shape": meta["shape"],
        "scale_factor": meta["scale_factor"],
        "add_offset": meta["add_offset"],
    }
    return df, meta


def cargar_tabla(escenas=ESCENAS, bbox=BBOX, raw_dir=RAW_DIR):
    """Carga varias escenas y devuelve (tabla combinada, metadatos por escena)."""
    tablas = []
    metadatos = {}
    for scene_id in escenas:
        df, meta = construir_tabla(scene_id, bbox=bbox, raw_dir=raw_dir)
        tablas.append(df)
        metadatos[scene_id] = meta
    tabla = pd.concat(tablas, ignore_index=True) if tablas else pd.DataFrame()
    return tabla, metadatos
