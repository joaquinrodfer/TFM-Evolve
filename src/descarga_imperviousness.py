"""Preparación y verificación del raw de Imperviousness Density (CLMS / HRL).

No hay credenciales en el repo: la descarga se hace una sola vez con la sesión
web del usuario en https://land.copernicus.eu/ (registro CLMS + EU Login) o en
WEkEO, y el fichero se coloca en local.

Producto elegido (época más cercana a 04/07/2023 · 22/07/2024 · 09/07/2025):
Imperviousness Density 2024, ráster 10 m, tesela E29N17 (EPSG:3035), que cubre
Sevilla. No hay edición 2025; la serie 3-anual más reciente es 2024.

Uso, desde la raíz del repo:
    python src/descarga_imperviousness.py
    python src/descarga_imperviousness.py --importar ruta/al/fichero.descargado
"""

import csv
import hashlib
import os
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "imperviousness"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
FUENTE = "imperviousness"
URL_CLMS = "https://land.copernicus.eu/en/products/high-resolution-layer-imperviousness/imperviousness-density-2024"
DOI_10M = "https://doi.org/10.2909/f0bcb6f0-d775-4218-bec1-13adea01ff8f"
PRODUCTO = "Imperviousness Density 2024 (raster 10 m), tesela E29N17, EPSG:3035"


def filas_fuente():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["fuente"] == FUENTE]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verificar():
    filas = filas_fuente()
    if not filas:
        return False
    ok = True
    for r in filas:
        p = RAIZ / "data" / "raw" / r["ruta"]
        correcto = (
            p.is_file()
            and p.stat().st_size == int(r["bytes"])
            and sha256(p) == r["sha256"]
        )
        ok = ok and correcto
        print(f"{'OK ' if correcto else 'FALLA'} {r['ruta']}")
    return ok


def instrucciones():
    print(f"Producto: {PRODUCTO}")
    print(f"CLMS (sesión web, registro + EU Login, sin credenciales en el repo): {URL_CLMS}")
    print(f"DOI 10 m: {DOI_10M}")
    print("Pestaña Download -> 'Download by area' sobre Sevilla (o WEkEO); guardar sin descomprimir.")
    print("No existe edición 2025: 2024 es la época más cercana a 2023-2025.")
    print("Tras bajar el fichero una sola vez: python src/descarga_imperviousness.py --importar <ruta_del_fichero>")


def importar(origen):
    origen = Path(origen)
    if not origen.is_file():
        raise SystemExit(f"No existe el fichero: {origen}")
    nombre = origen.name
    if not nombre.lower().endswith((".zip", ".tif", ".tiff")):
        raise SystemExit(f"Extensión inesperada (se espera .zip o .tif): {nombre}")
    DESTINO.mkdir(parents=True, exist_ok=True)
    destino = DESTINO / nombre
    ruta_rel = f"{FUENTE}/{nombre}"
    if destino.exists():
        print(f"ya existe: {ruta_rel}")
    else:
        shutil.copyfile(origen, destino)
        print(f"copiado: {ruta_rel}")
    bytes_ = destino.stat().st_size
    digesto = sha256(destino)
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f)
        campos = lector.fieldnames
        filas = list(lector)
    if any(r["ruta"] == ruta_rel for r in filas):
        print("Manifest: fila ya presente")
    else:
        with MANIFEST.open("a", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=campos).writerow({
                "scene_id": "",
                "banda": "",
                "fichero": nombre,
                "bytes": bytes_,
                "sha256": digesto,
                "fuente": FUENTE,
                "ruta": ruta_rel,
            })
        print(f"Manifest: añadida fila {ruta_rel} ({bytes_} bytes, {digesto})")
    if not verificar():
        raise SystemExit(1)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--importar":
        importar(sys.argv[2])
        return
    if verificar():
        print("Raw de Imperviousness completo y verificado frente al manifest.")
    else:
        instrucciones()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
