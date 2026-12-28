"""Intercambio de la carpeta de raw segun la rama activa (UHI Sevilla).

Cada rama feat/fuente-* trabaja con una sola carpeta dentro de data/raw/: la de su fuente.
El resto se conserva en cache local fuera del repo (--cache o UHI_RAW_CACHE).

Uso: python scripts/raw_por_rama.py --cache <ruta> [--verificar] [--rama <rama>]
"""

import argparse
import csv
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
MANIFEST = RAW / "raw_manifest.csv"

RAMA_A_FUENTE = {
    "feat/fuente-aemet": ("aemet", "aemet"),
    "feat/fuente-albedo-sentinel2": ("sentinel2", "sentinel2"),
    "feat/fuente-catastro-edificios": ("catastro", "catastro"),
    "feat/fuente-imperviousness-copernicus": ("imperviousness", "imperviousness"),
    "feat/fuente-ine-poblacion-renta": ("ine", "ine"),
    "feat/fuente-limite-municipal-cnig": ("cnig", "cnig"),
    "feat/fuente-lst-landsat": ("landsat", "lst-landsat"),
    "feat/fuente-sentinel2-ndvi": ("sentinel2", "sentinel2"),
    "feat/fuente-tcd-copernicus": ("tcd", "tcd"),
    "feat/fuente-urban-atlas": ("urban_atlas", "urban_atlas"),
}


def rama_activa():
    return subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=RAIZ, text=True).strip()


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mover(origen, destino):
    if destino.exists():
        raise SystemExit(f"Destino ya existe, no se sobrescribe: {destino}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(origen), str(destino))


def filas_fuente(fuente):
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["fuente"] == fuente]


def verificar(fuente, carpeta=None):
    if carpeta and not (RAW / carpeta).is_dir():
        print("SIN RAW LOCAL (pendiente de descarga):", fuente, "- ver README.md / docs/estado_fuentes.md")
        return False
    filas = filas_fuente(fuente)
    if not filas:
        print("Manifest: sin filas para", fuente)
        return True
    ok = True
    for r in filas:
        p = RAIZ / "data" / "raw" / r["ruta"]
        correcto = p.is_file() and p.stat().st_size == int(r["bytes"]) and sha256(p) == r["sha256"]
        ok = ok and correcto
        etiqueta = "OK " if correcto else "AUSENTE/FALLA"
        print(etiqueta, r["ruta"])
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", default=os.environ.get("UHI_RAW_CACHE"))
    ap.add_argument("--rama", default=None)
    ap.add_argument("--verificar", action="store_true")
    args = ap.parse_args()
    rama = args.rama or rama_activa()
    if rama not in RAMA_A_FUENTE:
        raise SystemExit(f"Rama no reconocida: {rama}")
    fuente, carpeta = RAMA_A_FUENTE[rama]
    if not args.cache and not args.verificar:
        raise SystemExit("Indicar --cache <ruta> o UHI_RAW_CACHE")
    cache = Path(args.cache).expanduser().resolve() if args.cache else None
    presentes = sorted(p for p in RAW.iterdir() if p.is_dir())
    esperada = RAW / carpeta
    fuera = [p for p in presentes if p.name != carpeta]
    print("Rama:", rama, "| fuente:", fuente, "| carpeta:", carpeta + "/")
    if args.verificar:
        for p in fuera:
            print("FUERA DE RAMA:", p.name + "/")
        estado = "EN RAMA" if esperada.is_dir() else "SIN RAW LOCAL"
        print(estado + ":", carpeta + "/")
        verificar(fuente, carpeta)
        return

    for p in fuera:
        mover(p, cache / p.name)
        print("A cache:", p.name + "/")
    if not esperada.is_dir() and (cache / carpeta).is_dir():
        mover(cache / carpeta, esperada)
        print("Desde cache:", carpeta + "/")
    elif esperada.is_dir():
        print("Ya en rama:", carpeta + "/")
    else:
        print("Sin raw local para", fuente)
    actuales = sorted(p.name for p in RAW.iterdir() if p.is_dir())
    if actuales not in ([], [carpeta]):
        raise SystemExit(f"Estado inesperado en data/raw/: {actuales}")
    verificar(fuente, carpeta)


if __name__ == "__main__":
    main()
