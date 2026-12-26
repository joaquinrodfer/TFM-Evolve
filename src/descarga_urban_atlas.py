"""Preparación y verificación del raw de Urban Atlas (CLMS / CDSE).

No hay credenciales en el repo: la descarga se hace una sola vez con la sesión
web del usuario (Copernicus Browser o CLMS con EU Login) y el fichero se coloca
en local.

Producto elegido (época más cercana a 04/07/2023 · 22/07/2024 · 09/07/2025):
Urban Atlas Land Cover/Land Use 2021, FUA ES004L3_SEVILLA, vector 0,25 ha
(FlatGeobuf), EPSG:3035. Cobertura de Sevilla confirmada en OData; no hay
edición 2023–2025 (ciclo 3-anual: 2012, 2015, 2018, 2021).

Uso, desde la raíz del repo:
    python src/descarga_urban_atlas.py
    python src/descarga_urban_atlas.py --importar ruta/al/fichero.descargado
"""

import csv
import hashlib
import os
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "urban_atlas"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
FUENTE = "urban_atlas"
URL_BROWSER = "https://browser.dataspace.copernicus.eu/"
URL_ODATA = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
URL_CLMS = "https://land.copernicus.eu/en/products/urban-atlas/urban-atlas-2018"
DOI_2018 = "https://doi.org/10.2909/fb4dffa1-6ceb-4cc0-8372-1ed354c285e6"
PRODUCTOS = {
    "2021_LCU": {
        "nombre": "CLMS_UA_LCU_S2021_V025ha_ES004L3_SEVILLA_03035_V01_R01_20260831",
        "id": "205cd24b-6ba1-4414-9478-eb24dd97c388",
    },
    "2018_LCU": {
        "nombre": "CLMS_UA_LCU_S2018_V025ha_ES004L3_SEVILLA_03035_V01_R00_20241025",
        "id": "91f6f555-4e95-4221-ad00-2602d8b6cb96",
    },
    "C2018_2021": {
        "nombre": "CLMS_UA_LCUC_C2018-2021_V010ha_ES004L3_SEVILLA_03035_V01_R00_20241025",
        "id": "f44eeaae-f496-48fc-b62a-5dcacba8660a",
    },
}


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
    print("Producto principal: Urban Atlas LCU 2021, FUA ES004L3_SEVILLA, vector 0,25 ha (FlatGeobuf), EPSG:3035")
    print(f"Copernicus Browser (sesión web, sin credenciales en el repo): {URL_BROWSER}")
    print(f"CLMS (EU Login): {URL_CLMS} | DOI 2018: {DOI_2018}")
    for clave, prod in PRODUCTOS.items():
        print(f"  {clave}: {prod['nombre']} | id OData {prod['id']}")
        print(f"    {URL_ODATA}({prod['id']})/$value")
    print("No hay edición 2023-2025: 2021 es la época más cercana a los veranos de referencia.")
    print("Si el fichero baja sin extensión, --importar le añade .fgb automáticamente.")
    print("Tras bajar el fichero una sola vez: python src/descarga_urban_atlas.py --importar <ruta_del_fichero>")


def importar(origen):
    origen = Path(origen)
    if not origen.is_file():
        raise SystemExit(f"No existe el fichero: {origen}")
    nombre = origen.name
    if not nombre.lower().endswith((".zip", ".fgb", ".geojson", ".gpkg")):
        if "." in nombre:
            raise SystemExit(f"Extensión inesperada (.zip, .fgb, .geojson o .gpkg): {nombre}")
        nombre += ".fgb"
        print(f"Fichero sin extensión; se guarda como {nombre} (FlatGeobuf)")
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
        print("Raw de Urban Atlas completo y verificado frente al manifest.")
    else:
        instrucciones()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
