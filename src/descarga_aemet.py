"""Descarga de AEMET OpenData: estaciones y datos diarios de julio (provincia de Sevilla).

Antes de ejecutar, crear un fichero .env en la raíz del repo con: AEMET_API_KEY=<tu clave>

La clave se pide en https://opendata.aemet.es/centrodedescargas/altaUsuario

Uso, desde la raíz del repo: python src/descarga_aemet.py
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = Path(os.environ.get("UHI_DATA_RAW", RAIZ / "data" / "raw")) / "aemet"
API = "https://opendata.aemet.es/opendata/api"
ANIOS = [2023, 2024, 2025]


def leer_clave():
    env = RAIZ / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8-sig").splitlines():
            if linea.startswith("AEMET_API_KEY="):
                return linea.split("=", 1)[1].strip()
    raise SystemExit("Falta AEMET_API_KEY en el fichero .env")


def get(url, cabeceras={}):
    peticion = urllib.request.Request(url, headers=cabeceras)
    for _ in range(3):
        try:
            with urllib.request.urlopen(peticion, timeout=60) as respuesta:
                return respuesta.read()
        except urllib.error.HTTPError as error:
            # La API devuelve 429 si se hacen demasiadas peticiones seguidas
            if error.code != 429:
                raise
            time.sleep(60)
    raise SystemExit("AEMET sigue devolviendo 429, probar más tarde")


def leer_json(contenido):
    # AEMET no responde en UTF-8
    return json.loads(contenido.decode("iso-8859-15"))


def descargar(ruta, nombre, clave):
    fichero = DESTINO / f"{nombre}.json"
    # El raw no se sobrescribe: si ya está descargado, se usa el que hay
    if fichero.exists():
        print(f"{nombre}: ya existe")
        return leer_json(fichero.read_bytes())

    # La API funciona en dos pasos. La primera petición (con la clave) no trae
    # los datos, sino dos URLs temporales: "datos" y "metadatos".
    respuesta = leer_json(get(API + ruta, {"api_key": clave}))
    if respuesta["estado"] != 200:
        raise SystemExit(f"{nombre}: {respuesta['estado']} {respuesta['descripcion']}")

    datos = get(respuesta["datos"])
    fichero.write_bytes(datos)
    # Los metadatos describen cada campo y sus unidades
    (DESTINO / f"{nombre}_metadatos.json").write_bytes(get(respuesta["metadatos"]))
    print(f"{nombre}: descargado")
    time.sleep(2)
    return leer_json(datos)


def main():
    clave = leer_clave()
    DESTINO.mkdir(parents=True, exist_ok=True)

    estaciones = descargar(
        "/valores/climatologicos/inventarioestaciones/todasestaciones",
        "inventario_estaciones",
        clave,
    )
    sevilla = [e["indicativo"] for e in estaciones if e["provincia"] == "SEVILLA"]
    print(f"Estaciones en la provincia de Sevilla: {len(sevilla)}")

    for anio in ANIOS:
        # Las fechas van como AAAA-MM-DDTHH:MM:SSUTC (los ":" codificados como %3A)
        # y se pueden pedir varias estaciones separadas por comas
        ruta = (
            "/valores/climatologicos/diarios/datos"
            f"/fechaini/{anio}-07-01T00%3A00%3A00UTC"
            f"/fechafin/{anio}-07-31T23%3A59%3A59UTC"
            f"/estacion/{','.join(sevilla)}"
        )
        filas = descargar(ruta, f"diarios_{anio}07", clave)
        print(f"  {len(filas)} filas")


if __name__ == "__main__":
    main()
