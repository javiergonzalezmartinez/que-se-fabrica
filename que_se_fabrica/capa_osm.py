"""Prepara la capa de OpenStreetMap: limpia, deduplica y clasifica por sector.

Las fichas de esta capa no están verificadas con la empresa: la actividad se
deduce del nombre y de las etiquetas de OpenStreetMap. El mapa las muestra
aparte, con un marcador hueco, para no mezclarlas con las fichas contrastadas.
"""
from __future__ import annotations

import re

from .geo import distancia_km

# Palabras que delatan la actividad en el nombre o en las etiquetas de OSM.
# El orden importa: gana la primera que aparece, así que lo específico va antes.
PISTAS = [
    ("ceramica", ("cerámic", "ceramic", "azulej")),
    ("construccion", ("terraz", "mármol", "marmol", "granito", "áridos", "aridos", "cantera", "ladrillo",
                      "brickyard", "quarry", "pavimento", "materiales de construcción")),
    ("bebidas", ("bodega", "viníc", "vinic", "vitivin", "embotelladora",
                 "agua mineral", "cervez")),
    ("agroindustria", ("pienso", "almazara", "aceite", "cooperativa", "harina")),
    ("alimentacion", ("congelaci", "helado", "lácte", "lacte", "queso", "cárnic", "carnic",
                      "aliment", "frigorífic", "frigorific")),
    ("energia", ("central hidroeléctrica", "central hidroelectric", "planta solar", "pfv",
                 "fotovoltaic", "central", "subestación", "subestacion", "cogeneración")),
    ("metal-mecanica", ("aluminio", "forja", "matriz", "carrocer", "metal", "aceros", "taller",
                        "maquinaria", "perfiles", "fundición", "fundicion")),
    ("logistica", ("logístic", "logistic", "almacén", "almacen", "depósito", "deposito",
                   "distribuidor", "transporte", "cash", "mercado")),
    ("envases", ("envase", "plástic", "plastic", "schütz", "schutz", "packaging", "embalaje")),
]

# Palabras que indican que no es una fábrica sino suelo urbanizado o un servicio.
NO_INDUSTRIAL = ("polígono industrial", "poligono industrial", "área industrial", "sector ", "punto limpio",
                 "depósito municipal", "deposito municipal", "dirección general",
                 "estación starlink", "antigua cantera", "antiguo embarcadero", "casa de la",
                 "servicios generales", "interurbanos", "nuevos cultivos", "desguace")


# Instalaciones de OSM que la foto aérea desmiente: id y motivo.
DESCARTADAS = {
    645765517: "Reymat: ladrillera en ruinas",
}


def sector_inferido(nombre, etiquetas=None):
    """Sector probable a partir del nombre y las etiquetas. Devuelve un id de sector."""
    texto = (nombre or "").lower()
    etiquetas = etiquetas or {}
    texto += " " + " ".join(str(v).lower() for v in etiquetas.values())
    # El producto declarado en OSM manda cuando existe.
    producto = str(etiquetas.get("product") or "").lower()
    if producto:
        if any(p in producto for p in ("pistach", "frut", "verdur", "aceit", "vino", "leche", "carne")):
            return "agroindustria"
        if any(p in producto for p in ("brick", "ladrillo")):
            return "construccion"
        if any(p in producto for p in ("tile", "ceramic")):
            return "ceramica"
    for sector, pistas in PISTAS:
        if any(p in texto for p in pistas):
            return sector
    if etiquetas.get("power") == "plant":
        return "energia"
    return "otros"


def es_suelo_o_servicio(nombre):
    texto = (nombre or "").lower()
    return any(p in texto for p in NO_INDUSTRIAL)


def _normaliza(texto):
    import unicodedata

    sin = unicodedata.normalize("NFKD", texto or "")
    return " ".join("".join(c for c in sin if not unicodedata.combining(c)).lower().split())


def _mismo_nombre(a, b):
    """True si el nombre de la ficha aparece casi entero en el nombre de OSM."""
    na, nb = _normaliza(a), _normaliza(b)
    if not na or not nb:
        return False
    primera = na.split("(")[0].strip()
    return primera in nb or nb in primera


def _ficha_de(el, empresas, tolerancia_km):
    """Ficha contrastada que corresponde a una instalación de OSM, o None.

    Manda el osm_id escrito en la ficha o en uno de sus centros; después, el nombre
    a menos de 1,5 km; y por último la cercanía, solo para fichas sin osm_id propio.
    Así dos naves vecinas (Franpesa y ALUM están a 14 m) no se confunden.
    """
    for e in empresas:
        if el["osm_id"] in [e.get("osm_id")] + [c.get("osm_id") for c in e.get("centros") or []]:
            return e
    distancias = [(distancia_km(e["lat"], e["lon"], el["lat"], el["lon"]), e) for e in empresas]
    for d, e in distancias:
        if d <= 1.5 and _mismo_nombre(e["nombre"], el["nombre"]):
            return e
    cercanas = [(d, e) for d, e in distancias if d <= tolerancia_km and not e.get("osm_id")]
    return min(cercanas, key=lambda x: x[0])[1] if cercanas else None


def preparar(osm, empresas, radio_km=30.0, centro=(39.9633, -4.8306), tolerancia_km=0.08):
    """Devuelve (capa, osm_ids_emparejados).

    - descarta suelo industrial y servicios (no son fábricas),
    - descarta lo que cae fuera del radio,
    - descarta duplicados de fichas verificadas (a menos de 80 m) y devuelve
      el osm_id que corresponde a cada ficha para poder enlazarlo.
    """
    capa, emparejados = [], {}
    vistos = []
    for el in osm:
        d = distancia_km(centro[0], centro[1], el["lat"], el["lon"])
        if d > radio_km:
            continue
        if es_suelo_o_servicio(el["nombre"]) or el["osm_id"] in DESCARTADAS:
            continue
        if (el.get("etiquetas") or {}).get("industrial") == "agriculture":
            continue
        cercana = _ficha_de(el, empresas, tolerancia_km)
        if cercana is not None:
            emparejados.setdefault(cercana["id"], el["osm_id"])
            continue
        # Misma instalación etiquetada dos veces (mismo nombre, menos de 400 m).
        repetida = any(
            o["nombre"].lower() == el["nombre"].lower()
            and distancia_km(o["lat"], o["lon"], el["lat"], el["lon"]) < 0.4
            for o in vistos
        )
        if repetida:
            continue
        vistos.append(el)
        el = dict(el)
        el["sector"] = sector_inferido(el["nombre"], el.get("etiquetas"))
        el["distancia_km"] = round(d, 1)
        capa.append(el)
    capa.sort(key=lambda x: (x["municipio"] or "zz", x["nombre"]))
    return capa, emparejados
