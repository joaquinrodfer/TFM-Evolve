"""Configuración del pipeline UHI: rutas, AOI y escenas."""
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = Path(os.environ.get("UHI_DATA_RAW", str(REPO_ROOT / "data" / "raw")))
SILVER_DIR = REPO_ROOT / "data" / "silver"

BBOX = (-6.03, 37.35, -5.94, 37.42)

ESCENAS = [
    "LC08_L2SP_202034_20230704_20230717_02_T1",
    "LC08_L2SP_202034_20240722_20240731_02_T1",
    "LC08_L2SP_202034_20250709_20250715_02_T1",
]
