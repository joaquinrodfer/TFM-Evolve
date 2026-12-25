"""Preparación y verificación del raw de límites municipales (CNIG / IGN).

El Centro de Descargas del CNIG protege la descarga con reCAPTCHA, por lo que
los ficheros se bajan manualmente desde:
https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos

Uso, desde la raíz del repo:
    python src/descarga_cnig.py
    python src/descarga_cnig.py --extraer ruta/al/LINEAS_LIMITE.ZIP
"""

import csv
import hashlib
import os
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "cnig"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
URL_PRODUCTO = (
    "https://centrodedescargas.cnig.es/CentroDescargas/"
    "limites-municipales-provinciales-autonomicos"
)
SECUENCIALES = {
    "actual_shapefile": "9000029",
    "historico_2023_geopackage": "12969663",
    "historico_2024_geopackage": "12969664",
}
CAPA_UTIL = "recintos_municipales_inspire_peninbal_etrs89"
EXTENSIONES = (".shp", ".dbf", ".shx", ".prj", ".cpg")


def filas_cnig():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["fuente"] == "cnig"]


def verificar():
    filas = filas_cnig()
    if not filas:
        raise SystemExit("No hay filas de cnig en data/raw/raw_manifest.csv")
    ok = True
    for r in filas:
        p = RAIZ / "data" / "raw" / r["ruta"]
        presente = p.is_file()
        correcto = (
            presente
            and p.stat().st_size == int(r["bytes"])
            and hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        )
        ok = ok and correcto
        print(f"{'OK ' if correcto else 'FALLA'} {r['ruta']}")
    return ok


def instrucciones():
    print(f"Producto: {URL_PRODUCTO}")
    for nombre, sec in SECUENCIALES.items():
        print(f"  {nombre}: {URL_PRODUCTO}/detalleArchivo?sec={sec}")
    print(f"Destino de los ficheros: {DESTINO}")
    print("La descarga requiere resolver el reCAPTCHA de la página; no se guardan credenciales.")
    print("Tras bajar el ZIP: python src/descarga_cnig.py --extraer <ruta_del_zip>")


def extraer(zip_path):
    zip_path = Path(zip_path)
    if not zip_path.is_file():
        raise SystemExit(f"No existe el ZIP: {zip_path}")
    DESTINO.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        miembros = {
            (n[len("SIGLIM_Publico_INSPIRE/"):] if n.startswith("SIGLIM_Publico_INSPIRE/") else n): n
            for n in z.namelist()
        }
        util = [n for n in miembros if CAPA_UTIL in n and n.lower().endswith(EXTENSIONES)]
        doc = [
            n
            for n in miembros
            if n.lower().endswith((".pdf", ".xml"))
            and Path(n).name in ("Leeme BDDAE.pdf", "20190208MetadatosDivisionesAdministrativas.xml")
        ]
        for nombre in util + doc:
            destino = (DESTINO / nombre).resolve()
            if not destino.is_relative_to(DESTINO.resolve()):
                raise SystemExit(f"Ruta fuera del destino: {nombre}")
            if destino.exists():
                print(f"ya existe: {nombre}")
                continue
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(z.read(miembros[nombre]))
            print(f"extraido: {nombre}")
    print("Comprueba los hashes con: python src/descarga_cnig.py")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--extraer":
        extraer(sys.argv[2])
        return
    if verificar():
        print("Raw de CNIG completo y verificado frente al manifest.")
    else:
        instrucciones()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
