"""Preparación y verificación del raw de INE (renta y población por sección censal).

No hay credenciales en el repo: las descargas se hacen una sola vez desde el
portal del INE y los ficheros se colocan en local para verificarlos frente al
manifest común completo.

Ficheros de la fuente `ine`:
- `31205.csv` (Indicadores de renta media y mediana, serie 2015-2024)
- `31213.csv` (Demografía por sección censal, serie 2015-2024)
- `seccionado_{2023,2024,2025}.zip` (delimitadores de secciones censales)

Uso, desde la raíz del repo:
    python src/descarga_ine.py
    python src/descarga_ine.py --importar ruta/al/fichero.descargado
"""

import csv
import hashlib
import os
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "ine"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
FUENTE = "ine"
URL_RENTA = "https://www.ine.es/jaxiT3/Tabla.htm?t=31205&L=0"
URL_DEMOGRAFIA = "https://www.ine.es/jaxiT3/Tabla.htm?t=31213&L=0"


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
    print("Fuente INE: renta y población por sección censal (CUSEC), anual 2023, 2024 y 2025.")
    print(f"Renta (tabla 31205): {URL_RENTA}")
    print(f"Demografía (tabla 31213): {URL_DEMOGRAFIA}")
    print("Seccionados 2023, 2024 y 2025: INE > Geografía > Delimitadores geográficos > Secciones censales.")
    for r in filas_fuente():
        print(f"  {r['ruta']} ({r['bytes']} bytes, SHA-256 {r['sha256']})")
    print("Tras bajar los ficheros una sola vez: python src/descarga_ine.py --importar <ruta_del_fichero>")


def importar(origen):
    origen = Path(origen)
    if not origen.is_file():
        raise SystemExit(f"No existe el fichero: {origen}")
    nombre = origen.name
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
    coincidencia = [r for r in filas if r["ruta"] == ruta_rel]
    if coincidencia:
        if coincidencia[0]["sha256"] == digesto and int(coincidencia[0]["bytes"]) == bytes_:
            print("Manifest: fila ya presente y coincide")
        else:
            raise SystemExit("Manifest: el fichero no coincide con el SHA-256 o el tamaño registrado")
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
        print("Raw de INE completo y verificado frente al manifest.")
    else:
        instrucciones()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
