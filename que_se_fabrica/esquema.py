"""Validación del conjunto de datos: lo que el mapa da por bueno antes de publicarse."""
from __future__ import annotations

import datetime
import json
import pathlib
import re
from urllib.parse import urlparse

from .geo import en_bbox
from .productos import DIBUJOS
from .sectores import BBOX, CONFIANZAS, ESTADOS, POR_ID, PRECISIONES

CAMPOS_OBLIGATORIOS = ("id", "nombre", "sector", "producto", "municipio", "lat", "lon",
                       "estado", "precision", "ubicacion_como", "confianza", "fuentes")


def cargar(ruta):
    """Lee un JSON de datos (empresas o extracción de OSM)."""
    return json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))


def fecha_valida(texto, hoy=None):
    """True para AAAA, AAAA-MM o AAAA-MM-DD reales y no futuras."""
    if not re.fullmatch(r"\d{4}(-\d{2}){0,2}", str(texto)):
        return False
    partes = [int(p) for p in str(texto).split("-")] + [1, 1]
    try:
        fecha = datetime.date(*partes[:3])
    except ValueError:
        return False
    # Un día de margen: la fecha se escribe en hora española y se valida en UTC.
    return fecha <= (hoy or datetime.date.today()) + datetime.timedelta(days=1)


def validar_empresa(e):
    """Devuelve la lista de problemas de una ficha. Lista vacía = ficha válida."""
    fallos = []
    for campo in CAMPOS_OBLIGATORIOS:
        if campo not in e:
            fallos.append(f"falta el campo obligatorio '{campo}'")
    if fallos:
        return fallos

    if not str(e["nombre"]).strip():
        fallos.append("nombre vacío")
    if e.get("en_breve") is not None and not 0 < len(str(e["en_breve"]).strip()) <= 30:
        fallos.append("en_breve debe ser null o un producto en 30 caracteres como mucho")
    if e["sector"] not in POR_ID:
        fallos.append(f"sector desconocido: {e['sector']!r}")
    if e["estado"] not in ESTADOS:
        fallos.append(f"estado desconocido: {e['estado']!r}")
    if e["precision"] not in PRECISIONES:
        fallos.append(f"precisión desconocida: {e['precision']!r}")
    if e["confianza"] not in CONFIANZAS:
        fallos.append(f"confianza desconocida: {e['confianza']!r}")

    try:
        lat, lon = float(e["lat"]), float(e["lon"])
    except (TypeError, ValueError):
        fallos.append("lat/lon no numéricos")
    else:
        if not en_bbox(lat, lon, BBOX):
            fallos.append(f"coordenadas fuera de la comarca: {lat}, {lon}")

    if e.get("en_breve") and e["en_breve"] not in DIBUJOS:
        fallos.append(f"falta el dibujo de «{e['en_breve']}» en productos.py")
    if not str(e["ubicacion_como"] or "").strip():
        fallos.append("ubicacion_como debe decir con qué se ha comprobado el sitio")
    for c in e.get("centros") or []:
        if not c.get("nombre") or not c.get("municipio") or c.get("precision") not in PRECISIONES:
            fallos.append("cada centro necesita nombre, municipio y precisión")
        elif not en_bbox(c.get("lat", 0), c.get("lon", 0), BBOX):
            fallos.append(f"centro fuera de la comarca: {c['nombre']}")

    if e.get("empleo") is not None:
        if not isinstance(e["empleo"], int) or e["empleo"] <= 0:
            fallos.append("empleo debe ser un entero positivo o null")
        if e.get("empleo_alcance") not in ("planta", "empresa", "grupo"):
            fallos.append("empleo_alcance debe ser planta, empresa o grupo cuando hay empleo")

    if e.get("superficie_m2") is not None:
        if not isinstance(e["superficie_m2"], (int, float)) or e["superficie_m2"] <= 0:
            fallos.append("superficie_m2 debe ser un número positivo o null")

    fuentes = e.get("fuentes")
    if not isinstance(fuentes, list) or not fuentes:
        fallos.append("cada ficha necesita al menos una fuente")
    else:
        for f in fuentes:
            if not isinstance(f, dict) or not f.get("url") or not f.get("titulo"):
                fallos.append("fuente incompleta: hacen falta titulo y url")
                continue
            u = urlparse(f["url"])
            if u.scheme != "https" or not u.netloc:
                fallos.append(f"fuente con URL no válida: {f['url']}")
            if f.get("fecha") is not None and not fecha_valida(f["fecha"]):
                fallos.append(f"fecha de fuente no válida o futura: {f['fecha']!r}")
    return fallos


def validar_datos(datos):
    """Valida el conjunto completo. Devuelve una lista de cadenas 'id: problema'."""
    fallos = []
    if not isinstance(datos, dict) or "empresas" not in datos:
        return ["el JSON no tiene la clave 'empresas'"]
    if not datos["empresas"]:
        return ["no hay ninguna empresa"]
    actualizado = datos.get("meta", {}).get("actualizado")
    if not actualizado or not fecha_valida(actualizado):
        fallos.append(f"meta.actualizado no es una fecha válida o está en el futuro: {actualizado!r}")
    vistos = set()
    for e in datos["empresas"]:
        ident = e.get("id") or "(sin id)"
        if ident in vistos:
            fallos.append(f"{ident}: id duplicado")
        vistos.add(ident)
        for problema in validar_empresa(e):
            fallos.append(f"{ident}: {problema}")
    return fallos
