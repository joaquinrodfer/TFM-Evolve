"""Preparación y verificación del raw de Tree Cover Density (CLMS / CDSE).

Los productos CDSE requieren sesión web: no se guardan credenciales ni `.env`.
Descargar una sola vez desde el navegador y colocar el ZIP en local:
https://browser.dataspace.copernicus.eu/

Uso, desde la raíz del repo:
    python src/descarga_tcd.py
    python src/descarga_tcd.py --importar ruta/al/CLMS_HRLVLCC_TCD_S2023_R10m_E29N17_03035_V01_R00.zip
"""

import csv
import hashlib
import os
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "tcd"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
URL_BROWSER = "https://browser.dataspace.copernicus.eu/"
URL_ODATA = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
PRODUCTOS = {
    "2023": {
        "nombre": "CLMS_HRLVLCC_TCD_S2023_R10m_E29N17_03035_V01_R00",
        "id": "005100f2-e52a-428d-80e3-c4df91c910c6",
    },
    "2024": {
        "nombre": "CLMS_HRLVLCC_TCD_S2024_R10m_E29N17_03035_V01_R00",
        "id": "b939b291-4b90-420a-bb4b-632890fe547b",
    },
}


def filas_tcd():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["fuente"] == "tcd"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verificar():
    filas = filas_tcd()
    if not filas:
        raise SystemExit("No hay filas de tcd en data/raw/raw_manifest.csv")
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
    for anio, prod in PRODUCTOS.items():
        print(f"  {anio}: {prod['nombre']} | id OData {prod['id']}")
        print(f"    {URL_ODATA}({prod['id']})")
    print("No existe edición 2025: la serie termina en 2024.")
    print("Tras bajar el ZIP una sola vez: python src/descarga_tcd.py --importar <ruta_del_zip>")


def importar(zip_path):
    zip_path = Path(zip_path)
    if not zip_path.is_file():
        raise SystemExit(f"No existe el ZIP: {zip_path}")
    nombre = zip_path.name
    if not nombre.endswith(".zip") or "CLMS_HRLVLCC_TCD_S" not in nombre or "E29N17" not in nombre:
        raise SystemExit(f"Nombre de producto TCD inesperado: {nombre}")
    DESTINO.mkdir(parents=True, exist_ok=True)
    destino = DESTINO / nombre
    ruta_rel = f"tcd/{nombre}"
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
                "fuente": "tcd",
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
        print("Raw de TCD completo y verificado frente al manifest.")
    else:
        instrucciones()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
