"""Genera docs/datos.js, el fichero de datos que consume la demo del navegador."""
from __future__ import annotations

import json
import pathlib

from .capa_osm import preparar
from .esquema import cargar
from .estadisticas import resumen
from .sectores import BBOX, SECTORES

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RADIO_KM = 30.0
CENTRO = (39.9633, -4.8306)


def construir(empresas_datos, osm_datos):
    empresas = empresas_datos["empresas"]
    capa, emparejados = preparar(osm_datos["elementos"], empresas, radio_km=RADIO_KM, centro=CENTRO)
    for e in empresas:
        if not e.get("osm_id"):
            e["osm_id"] = emparejados.get(e["id"])
    return {
        "meta": dict(empresas_datos["meta"], ambito_km=RADIO_KM, centro=list(CENTRO), bbox=list(BBOX)),
        "sectores": SECTORES,
        "empresas": empresas,
        "osm": capa,
        "resumen": resumen(empresas),
        "osm_resumen": {
            "elementos": len(capa),
            "municipios": len({o["municipio"] for o in capa if o.get("municipio")}),
            "emparejados": len(emparejados),
        },
    }


def generar(salida=None):
    datos = construir(cargar(RAIZ / "datos" / "empresas.json"), cargar(RAIZ / "datos" / "osm_industrial.json"))
    salida = pathlib.Path(salida or RAIZ / "docs" / "datos.js")
    salida.parent.mkdir(parents=True, exist_ok=True)
    texto = "// Generado por scripts/generar_demo.py: no editar a mano.\nwindow.QSF = "
    texto += json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    texto += ";\n"
    salida.write_text(texto, encoding="utf-8")
    return datos, salida


if __name__ == "__main__":
    d, ruta = generar()
    print(f"{len(d['empresas'])} fichas y {len(d['osm'])} elementos OSM -> {ruta}")
