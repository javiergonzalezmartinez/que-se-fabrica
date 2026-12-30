#!/usr/bin/env python3
"""Regenera docs/datos.js a partir de datos/empresas.json y datos/osm_industrial.json."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from que_se_fabrica.demo import generar  # noqa: E402

if __name__ == "__main__":
    datos, ruta = generar()
    print(f"{len(datos['empresas'])} fichas y {len(datos['osm'])} elementos OSM -> {ruta}")
    print("empleo declarado (comparable):", datos["resumen"]["empleo_comparable"])
