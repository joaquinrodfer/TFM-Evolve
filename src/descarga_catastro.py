"""Descarga de edificios INSPIRE del Catastro para Sevilla (sin credenciales).

El servicio ATOM de la Dirección General del Catastro publica los datos
transformados por municipio, con actualización semestral. El código catastral
del municipio de Sevilla es 41900 (distinto del código INE 41091).

Uso, desde la raíz del repo: python src/descarga_catastro.py
"""

import csv
import hashlib
import os
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "catastro"
MANIFEST = RAIZ / "data" / "raw" / "raw_manifest.csv"
URL_ATOM = "https://www.catastro.hacienda.gob.es/INSPIRE/buildings/41/ES.SDGC.bu.atom_41.xml"
URL_LICENCIA = "https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf"
MUNICIPIO = "41900-SEVILLA"
NS = {"a": "http://www.w3.org/2005/Atom"}


def leer_feed():
    with urllib.request.urlopen(URL_ATOM, timeout=60) as r:
        root = ET.fromstring(r.read())
    for entry in root.findall("a:entry", NS):
        titulo = (entry.findtext("a:title", namespaces=NS) or "").strip()
        if MUNICIPIO in titulo:
            enlace = next(
                (l.attrib["href"] for l in entry.findall("a:link", NS) if l.attrib.get("rel") == "enclosure"),
                None,
            )
            return titulo, entry.findtext("a:updated", namespaces=NS), enlace
    raise SystemExit(f"No se encontro la entrada {MUNICIPIO} en {URL_ATOM}")


def descargar(url, nombre):
    destino = DESTINO / nombre
    if destino.exists():
        print(f"{nombre}: ya existe")
        return
    with urllib.request.urlopen(url, timeout=180) as r, destino.open("wb") as out:
        out.write(r.read())
    print(f"{nombre}: descargado")


def verificar():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        filas = [r for r in csv.DictReader(f) if r["fuente"] == "catastro"]
    todos_ok = bool(filas)
    for r in filas:
        p = RAIZ / "data" / "raw" / r["ruta"]
        ok = (
            p.is_file()
            and p.stat().st_size == int(r["bytes"])
            and hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        )
        todos_ok = todos_ok and ok
        print(f"{'OK ' if ok else 'FALLA'} {r['ruta']}")
    return todos_ok


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    titulo, actualizado, enlace = leer_feed()
    print(f"{titulo} | actualizado: {actualizado}")
    descargar(enlace, Path(enlace).name)
    descargar(URL_LICENCIA, "Licencia.pdf")
    if not verificar():
        raise SystemExit("Revisar los hashes frente a data/raw/raw_manifest.csv")


if __name__ == "__main__":
    main()
