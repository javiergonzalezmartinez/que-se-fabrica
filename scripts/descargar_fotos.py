#!/usr/bin/env python3
"""Descarga la foto aérea de cada fábrica y el contorno de su nave.

- Fotos: ortofoto PNOA de máxima actualidad del Instituto Geográfico Nacional
  (WMS, licencia CC BY 4.0). Van a docs/fotos/<id>.jpg, con una miniatura <id>-p.jpg.
- Contornos: API de OpenStreetMap (ODbL 1.0). Van a datos/contornos.json.

Solo se fotografían las fichas y los centros con `foto_m` (ancho de la foto en metros).
Necesita Pillow. Uso: python3 scripts/descargar_fotos.py [id ...]
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageEnhance

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FOTOS = RAIZ / "docs" / "fotos"
CONTORNOS = RAIZ / "datos" / "contornos.json"
WMS = "https://www.ign.es/wms-inspire/pnoa-ma"
OSM = "https://api.openstreetmap.org/api/0.6/way/{}/full.json"
UA = "QueSeFabrica/1.0 (proyecto de datos abiertos; contacto: github.com/javiergonzalezmartinez)"
ANCHO, ALTO = 960, 540


def leer(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
        return r.read()


def foto(lat, lon, metros):
    """Imagen de `metros` de ancho centrada en el punto."""
    dlon = metros / 2 / (111_320 * math.cos(math.radians(lat)))
    dlat = metros * ALTO / ANCHO / 2 / 111_132
    q = urllib.parse.urlencode({
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": "OI.OrthoimageCoverage",
        "STYLES": "", "CRS": "EPSG:4326", "FORMAT": "image/jpeg", "WIDTH": ANCHO, "HEIGHT": ALTO,
        "BBOX": f"{lat - dlat},{lon - dlon},{lat + dlat},{lon + dlon}",
    })
    im = Image.open(io.BytesIO(leer(f"{WMS}?{q}"))).convert("RGB")
    # La ortofoto sale algo lavada: un poco más de contraste y de color.
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.25)


def contorno(osm_id):
    """Vértices [lat, lon] de la vía de OSM."""
    datos = json.loads(leer(OSM.format(osm_id)))["elements"]
    nodos = {e["id"]: [round(e["lat"], 5), round(e["lon"], 5)] for e in datos if e["type"] == "node"}
    via = next(e for e in datos if e["type"] == "way")
    return [nodos[n] for n in via["nodes"]]


def main():
    solo = set(sys.argv[1:])
    empresas = json.loads((RAIZ / "datos" / "empresas.json").read_text(encoding="utf-8"))["empresas"]
    osm = json.loads((RAIZ / "datos" / "osm_industrial.json").read_text(encoding="utf-8"))["elementos"]
    vias = {e["osm_id"] for e in osm if e["osm_tipo"] == "way"}
    contornos = json.loads(CONTORNOS.read_text(encoding="utf-8")) if CONTORNOS.exists() else {}
    FOTOS.mkdir(parents=True, exist_ok=True)
    for e in empresas:
        if solo and e["id"] not in solo:
            continue
        for i, sitio in enumerate([e] + (e.get("centros") or [])):
            nombre = e["id"] if i == 0 else f"{e['id']}-{i + 1}"
            if sitio.get("foto_m"):
                im = foto(sitio["lat"], sitio["lon"], sitio["foto_m"])
                im.save(FOTOS / f"{nombre}.jpg", quality=72, optimize=True, progressive=True)
                im.crop((210, 0, 750, 540)).resize((168, 168), Image.LANCZOS).save(
                    FOTOS / f"{nombre}-p.jpg", quality=72, optimize=True)
                print("foto", nombre)
                time.sleep(0.5)
            if sitio.get("osm_id") in vias and str(sitio["osm_id"]) not in contornos:
                contornos[str(sitio["osm_id"])] = contorno(sitio["osm_id"])
                print("contorno", nombre)
                time.sleep(0.5)
    vigentes = {str(s.get("osm_id")) for e in empresas for s in [e] + (e.get("centros") or [])}
    contornos = {k: v for k, v in sorted(contornos.items()) if k in vigentes}
    CONTORNOS.write_text(json.dumps(contornos, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
