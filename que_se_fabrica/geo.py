"""Geometría mínima: distancias y comprobaciones de ámbito. Sin dependencias externas."""
from __future__ import annotations

import math

RADIO_TIERRA_KM = 6371.0088


def distancia_km(lat1, lon1, lat2, lon2):
    """Distancia en kilómetros entre dos puntos (haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * RADIO_TIERRA_KM * math.asin(math.sqrt(a))


def en_bbox(lat, lon, bbox):
    """True si el punto cae dentro de (sur, oeste, norte, este)."""
    sur, oeste, norte, este = bbox
    return sur <= lat <= norte and oeste <= lon <= este


def centro(items, clave_lat="lat", clave_lon="lon"):
    """Centro medio (sin ponderar) de una lista de fichas."""
    items = [i for i in items if i.get(clave_lat) is not None and i.get(clave_lon) is not None]
    if not items:
        return None
    return (
        sum(i[clave_lat] for i in items) / len(items),
        sum(i[clave_lon] for i in items) / len(items),
    )


def mas_cercana(items, lat, lon, clave_lat="lat", clave_lon="lon"):
    """Ficha más próxima a un punto, con su distancia en km."""
    mejor, mejor_d = None, None
    for it in items:
        if it.get(clave_lat) is None or it.get(clave_lon) is None:
            continue
        d = distancia_km(lat, lon, it[clave_lat], it[clave_lon])
        if mejor_d is None or d < mejor_d:
            mejor, mejor_d = it, d
    return mejor, mejor_d
