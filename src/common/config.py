"""Configuración compartida de rutas de datos."""
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = Path(os.environ.get("UHI_DATA_RAW", str(REPO_ROOT / "data" / "raw")))
SILVER_DIR = REPO_ROOT / "data" / "silver"
