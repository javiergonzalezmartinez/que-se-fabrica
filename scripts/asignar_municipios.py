#!/usr/bin/env python3
"""Asigna a cada instalación de datos/osm_industrial.json su municipio.

Método: descarga de OpenStreetMap los términos municipales (relaciones
boundary=administrative, admin_level=8) de la caja de la comarca y comprueba en
qué polígono cae cada punto (ray casting). Todo el cálculo es local y reproducible.

Uso: python3 scripts/asignar_municipios.py
"""
from __future__ import annotations

import json
import pathlib
import urllib.parse
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
OSM = RAIZ / "datos" / "osm_industrial.json"
CACHE = RAIZ / "datos" / "osm" / "municipios_geom.json"
ENDPOINT = "https://overpass-api.de/api/interpreter"
UA = "QueSeFabrica/1.0 (proyecto de datos abiertos; contacto: github.com/javiergonzalezmartinez)"
BBOX = (39.60, -5.20, 40.30, -4.45)

QUERY = """
[out:json][timeout:180];
relation["boundary"="administrative"]["admin_level"="8"]({bbox});
out geom;
""".strip()


def descargar():
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    q = QUERY.format(bbox=",".join(str(v) for v in BBOX))
    req = urllib.request.Request(
        ENDPOINT, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": UA}
    )
    with urllib.request.urlopen(req, timeout=240) as r:
        bruto = json.loads(r.read().decode())
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(bruto), encoding="utf-8")
    return bruto


def anillos(rel):
    """Une los segmentos 'outer' de una relación en anillos cerrados (lat, lon)."""
    segmentos = []
    for m in rel.get("members", []):
        if m.get("type") != "way" or m.get("role") not in ("outer", ""):
            continue
        geom = m.get("geometry") or []
        if len(geom) >= 2:
            segmentos.append([(c["lat"], c["lon"]) for c in geom])
    anillos = []
    while segmentos:
        actual = segmentos.pop(0)
        cambio = True
        while cambio and actual[0] != actual[-1]:
            cambio = False
            for i, seg in enumerate(segmentos):
                if seg[0] == actual[-1]:
                    actual += seg[1:]
                    segmentos.pop(i)
                    cambio = True
                    break
                if seg[-1] == actual[-1]:
                    actual += list(reversed(seg))[1:]
                    segmentos.pop(i)
                    cambio = True
                    break
                if seg[-1] == actual[0]:
                    actual = seg[:-1] + actual
                    segmentos.pop(i)
                    cambio = True
                    break
                if seg[0] == actual[0]:
                    actual = list(reversed(seg))[:-1] + actual
                    segmentos.pop(i)
                    cambio = True
                    break
        if len(actual) > 3:
            anillos.append(actual)
    return anillos


def dentro(punto, anillo):
    """Ray casting sobre (lat, lon)."""
    lat, lon = punto
    dentro_ = False
    n = len(anillo)
    j = n - 1
    for i in range(n):
        yi, xi = anillo[i]
        yj, xj = anillo[j]
        if (xi > lon) != (xj > lon):
            corte = (yj - yi) * (lon - xi) / (xj - xi) + yi
            if lat < corte:
                dentro_ = not dentro_
        j = i
    return dentro_


def main():
    rels = [e for e in descargar().get("elements", []) if e.get("type") == "relation"]
    municipios = []
    for r in rels:
        nombre = r.get("tags", {}).get("name")
        if not nombre:
            continue
        for anillo in anillos(r):
            municipios.append((nombre, anillo))
    print(f"{len(rels)} términos municipales, {len(municipios)} anillos")

    datos = json.loads(OSM.read_text(encoding="utf-8"))
    asignados = 0
    for el in datos["elementos"]:
        punto = (el["lat"], el["lon"])
        el["municipio"] = None
        for nombre, anillo in municipios:
            if dentro(punto, anillo):
                el["municipio"] = nombre
                asignados += 1
                break
    OSM.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{asignados} de {len(datos['elementos'])} instalaciones con municipio asignado")
    sin = [e["nombre"] for e in datos["elementos"] if not e.get("municipio")]
    print("sin municipio:", sin[:10], "..." if len(sin) > 10 else "")


if __name__ == "__main__":
    main()
