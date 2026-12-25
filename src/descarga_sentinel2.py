"""Preparación y verificación del raw de Sentinel-2 L2A (NDVI y albedo).

Los productos CDSE requieren sesión web: no se guardan credenciales ni `.env`.
Descargar una sola vez desde el navegador y colocar el ZIP sin descomprimir en local:
https://browser.dataspace.copernicus.eu/

Uso, desde la raíz del repo:
    python src/descarga_sentinel2.py
    python src/descarga_sentinel2.py --importar ruta/al/<producto>.zip
"""

import csv
import hashlib
import os
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "sentinel2"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
URL_BROWSER = "https://browser.dataspace.copernicus.eu/"
URL_ODATA = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
PRODUCTOS = {
    "2023": {
        "safe": "S2A_MSIL2A_20230730T110621_N0510_R137_T30STG_20240913T184310.SAFE",
        "id": "25cd0cc5-ee22-4913-9b6e-a005b43b788c",
        "cloud_cover_pct": 0.004409,
    },
    "2024": {
        "safe": "S2B_MSIL2A_20240709T110619_N0510_R137_T30STG_20240709T124154.SAFE",
        "id": "00e2fc87-194f-4460-b2cc-708b32bacbeb",
        "cloud_cover_pct": 0.003543,
    },
    "2025": {
        "safe": "S2A_MSIL2A_20250731T110651_N0511_R137_T30STG_20250731T163616.SAFE",
        "id": "b4be5f67-ce0d-49a4-ae1b-d7355bce8d4e",
        "cloud_cover_pct": 0.002004,
    },
}


def filas_sentinel2():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["fuente"] == "sentinel2"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verificar():
    filas = filas_sentinel2()
    if not filas:
        raise SystemExit("No hay filas de sentinel2 en data/raw/raw_manifest.csv")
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
    print(f"Navegador CDSE (sesión web, sin credenciales en el repo): {URL_BROWSER}")
    print("Mejor pasada limpia de cada julio sobre la tesela T30STG (Sevilla):")
    for anio, prod in PRODUCTOS.items():
        print(f"  {anio}: {prod['safe']} | cloudCover {prod['cloud_cover_pct']} %")
        print(f"    {URL_ODATA}({prod['id']})")
    print("Tras bajar los 3 ZIP una sola vez: python src/descarga_sentinel2.py --importar <ruta_del_zip>")


def importar(zip_path):
    zip_path = Path(zip_path)
    if not zip_path.is_file():
        raise SystemExit(f"No existe el ZIP: {zip_path}")
    nombre = zip_path.name
    if not nombre.endswith(".zip") or "MSIL2A" not in nombre or "T30STG" not in nombre:
        raise SystemExit(f"Nombre de producto Sentinel-2 inesperado: {nombre}")
    DESTINO.mkdir(parents=True, exist_ok=True)
    destino = DESTINO / nombre
    ruta_rel = f"sentinel2/{nombre}"
    if destino.exists():
        print(f"ya existe: {ruta_rel}")
    else:
        shutil.copyfile(zip_path, destino)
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
                "fuente": "sentinel2",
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
        print("Raw de Sentinel-2 completo y verificado frente al manifest.")
    else:
        instrucciones()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
