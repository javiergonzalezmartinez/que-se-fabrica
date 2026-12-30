"""Genera docs/datos.js, el fichero de datos que consume la demo del navegador."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re

from .capa_osm import preparar
from .esquema import cargar
from .estadisticas import resumen
from .productos import DIBUJOS
from .sectores import BBOX, SECTORES

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RADIO_KM = 30.0
CENTRO = (39.9633, -4.8306)
RECURSOS = ("datos.js", "filtros.js", "app.js", "estilos.css")


def fotos_de(e):
    """Fotos aéreas de la ficha y de sus otros centros (las descarga scripts/descargar_fotos.py)."""
    centros = e.get("centros") or []
    # Con varios centros, el pie de la primera foto dice cuál es.
    sitios = [dict(e, nombre=(e.get("poligono") or e["municipio"]).split(",")[0] if centros else None)] + centros
    return [
        {"src": e["id"] + (f"-{i + 1}" if i else ""), "de": s["nombre"]}
        for i, s in enumerate(sitios) if s.get("foto_m")
    ]


def construir(empresas_datos, osm_datos, contornos=None):
    empresas = [dict(e) for e in empresas_datos["empresas"]]
    enlaces = {el["osm_id"]: el["url"] for el in osm_datos["elementos"]}
    capa, emparejados = preparar(osm_datos["elementos"], empresas, radio_km=RADIO_KM, centro=CENTRO)
    for e in empresas:
        if not e.get("osm_id"):
            e["osm_id"] = emparejados.get(e["id"])
        # La dirección correcta depende del tipo (nodo, vía o relación): sale de la extracción.
        e["osm_url"] = enlaces.get(e["osm_id"])
        e["fotos"] = fotos_de(e)
        ids = [e["osm_id"]] + [c.get("osm_id") for c in e["centros"]]
        e["contornos"] = [contornos[str(i)] for i in ids if contornos and str(i) in contornos]
        del e["foto_m"]
        e["centros"] = [{k: v for k, v in c.items() if k not in ("foto_m", "osm_id")} for c in e["centros"]]
    return {
        "meta": dict(empresas_datos["meta"], ambito_km=RADIO_KM, centro=list(CENTRO), bbox=list(BBOX)),
        "sectores": SECTORES,
        "dibujos": DIBUJOS,
        "empresas": empresas,
        "osm": capa,
        "resumen": resumen(empresas),
        "osm_resumen": {
            "elementos": len(capa),
            "municipios": len({o["municipio"] for o in capa if o.get("municipio")}),
            "emparejados": len(emparejados),
        },
    }


def fuentes():
    """Los tres ficheros de datos de los que sale la demo."""
    return [cargar(RAIZ / "datos" / f"{n}.json") for n in ("empresas", "osm_industrial", "contornos")]


def generar(salida=None):
    datos = construir(*fuentes())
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
