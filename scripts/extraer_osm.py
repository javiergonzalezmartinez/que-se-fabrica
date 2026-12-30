#!/usr/bin/env python3
"""Descarga de OpenStreetMap las instalaciones industriales con nombre de la comarca
de Talavera de la Reina y guarda una copia limpia en datos/osm_industrial.json.

Fuente: Overpass API (https://overpass-api.de). Datos (c) colaboradores de OpenStreetMap,
licencia ODbL 1.0. Cada elemento guarda su id para poder enlazar la ficha original.

Uso:
    python3 scripts/extraer_osm.py            # consulta Overpass y reescribe el JSON
    python3 scripts/extraer_osm.py --sin-red  # solo recalcula areas del JSON guardado
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import urllib.parse
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "datos" / "osm_industrial.json"
CONSULTA = RAIZ / "datos" / "osm" / "consulta.overpass"

# Caja envolvente de la comarca de Talavera (con margen): sur, oeste, norte, este.
BBOX = (39.60, -5.20, 40.30, -4.45)
ENDPOINT = "https://overpass-api.de/api/interpreter"
UA = "QueSeFabrica/1.0 (proyecto de datos abiertos; contacto: github.com/javiergonzalezmartinez)"

QUERY = """
[out:json][timeout:120];
(
  nwr["man_made"="works"]({bbox});
  nwr["landuse"="industrial"]["name"]({bbox});
  nwr["building"="industrial"]["name"]({bbox});
  nwr["power"="plant"]({bbox});
  nwr["industrial"]({bbox});
  nwr["landuse"="quarry"]["name"]({bbox});
);
out geom tags;
""".strip()


def area_m2(coords):
    """Área aproximada en m² de un polígono lat/lon (proyección equirectangular local)."""
    if len(coords) < 4:
        return None
    lat0 = sum(c["lat"] for c in coords) / len(coords)
    m_lat = 111_132.0
    m_lon = 111_320.0 * math.cos(math.radians(lat0))
    pts = [(c["lon"] * m_lon, c["lat"] * m_lat) for c in coords]
    s = 0.0
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        s += x1 * y2 - x2 * y1
    return round(abs(s) / 2.0, 1)


def centro(geom):
    lats = [c["lat"] for c in geom]
    lons = [c["lon"] for c in geom]
    return sum(lats) / len(lats), sum(lons) / len(lons)


def tipo_de(tags):
    if tags.get("power") == "plant":
        return "central"
    if tags.get("landuse") == "quarry":
        return "cantera"
    if tags.get("man_made") == "works" or tags.get("building") == "industrial":
        return "fabrica"
    if tags.get("landuse") == "industrial":
        return "poligono"
    if tags.get("industrial"):
        return "instalacion"
    return "otro"


def descargar():
    q = QUERY.format(bbox=",".join(str(v) for v in BBOX))
    datos = urllib.parse.urlencode({"data": q}).encode()
    req = urllib.request.Request(ENDPOINT, data=datos, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def limpiar(bruto):
    salida = []
    for el in bruto.get("elements", []):
        tags = el.get("tags", {})
        nombre = (tags.get("name") or "").strip()
        if not nombre:
            continue
        if el["type"] == "node":
            lat, lon = el.get("lat"), el.get("lon")
            superficie = None
        else:
            geom = el.get("geometry") or []
            if not geom:
                continue
            lat, lon = centro(geom)
            superficie = area_m2(geom) if len(geom) > 3 else None
        if lat is None or lon is None:
            continue
        salida.append(
            {
                "osm_tipo": el["type"],
                "osm_id": el["id"],
                "nombre": nombre,
                "tipo": tipo_de(tags),
                "lat": round(lat, 6),
                "lon": round(lon, 6),
                "superficie_m2": superficie,
                "etiquetas": {
                    k: v
                    for k, v in tags.items()
                    if k
                    in (
                        "industrial",
                        "landuse",
                        "man_made",
                        "building",
                        "power",
                        "plant:source",
                        "operator",
                        "product",
                        "description",
                        "addr:city",
                        "addr:street",
                    )
                },
                "url": f"https://www.openstreetmap.org/{el['type']}/{el['id']}",
            }
        )
    salida.sort(key=lambda x: (-(x["superficie_m2"] or 0), x["nombre"]))
    return {
        "fuente": "OpenStreetMap via Overpass API",
        "licencia": "ODbL 1.0 (c) colaboradores de OpenStreetMap",
        "endpoint": ENDPOINT,
        "bbox": list(BBOX),
        "consulta": QUERY.format(bbox=",".join(str(v) for v in BBOX)),
        "descargado": __import__("datetime").date.today().isoformat(),
        "elementos": salida,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-red", action="store_true", help="no consulta Overpass; recalcula sobre el JSON guardado")
    args = ap.parse_args()
    if args.sin_red:
        bruto = {"elements": []}
        print("Modo sin red: no implementado para el JSON ya limpio.", file=sys.stderr)
        return 1
    bruto = descargar()
    limpio = limpiar(bruto)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(limpio, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(limpio['elementos'])} instalaciones con nombre -> {SALIDA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
