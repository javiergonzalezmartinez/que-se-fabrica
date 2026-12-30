"""Genera docs/datos.js, el fichero de datos que consume la demo del navegador."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re

from .capa_osm import preparar
from .esquema import cargar
from .estadisticas import resumen
from .sectores import BBOX, SECTORES

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RADIO_KM = 30.0
CENTRO = (39.9633, -4.8306)
RECURSOS = ("datos.js", "filtros.js", "app.js", "estilos.css")


def construir(empresas_datos, osm_datos):
    empresas = [dict(e) for e in empresas_datos["empresas"]]
    enlaces = {el["osm_id"]: el["url"] for el in osm_datos["elementos"]}
    capa, emparejados = preparar(osm_datos["elementos"], empresas, radio_km=RADIO_KM, centro=CENTRO)
    for e in empresas:
        if not e.get("osm_id"):
            e["osm_id"] = emparejados.get(e["id"])
        # La dirección correcta depende del tipo (nodo, vía o relación): sale de la extracción.
        e["osm_url"] = enlaces.get(e["osm_id"])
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
    sellar(salida.parent)
    return datos, salida


def sellar(docs):
    """Pone en index.html una marca con el contenido de cada recurso.

    Sin ella, quien ya visitó la web mezcla la página nueva con el código
    viejo que guardó su navegador.
    """
    indice = docs / "index.html"
    if not indice.exists():
        return
    html = indice.read_text(encoding="utf-8")
    for nombre in RECURSOS:
        marca = hashlib.sha256((docs / nombre).read_bytes()).hexdigest()[:8]
        html = re.sub(re.escape(nombre) + r"(\?v=[0-9a-f]*)?\"", f'{nombre}?v={marca}"', html)
    indice.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    d, ruta = generar()
    print(f"{len(d['empresas'])} fichas y {len(d['osm'])} elementos OSM -> {ruta}")
