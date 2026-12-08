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

QA_BITS = {
    "fill": 0,
    "nube_dilatada": 1,
    "cirro": 2,
    "nube": 3,
    "sombra_nube": 4,
    "nieve": 5,
    "despejado": 6,
    "agua": 7,
}
BITS_DESCARTE = ["fill", "nube_dilatada", "cirro", "nube", "sombra_nube"]
QA_K_MAX = 3.5
LST_C_MIN = -10.0
LST_C_MAX = 70.0
LST_C_ALTA = 60.0
