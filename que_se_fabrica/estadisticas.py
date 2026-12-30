"""Resúmenes para la cabecera del mapa y para los tests."""
from __future__ import annotations

from collections import Counter

from .sectores import POR_ID


EN_MARCHA = "en funcionamiento"


def empleo_declarado(empresas, comparable=True):
    """Suma de empleo declarado.

    Con comparable=True solo cuenta las cifras que se refieren a la planta o a la
    empresa de la comarca (no las de todo un grupo con plantas fuera) y que
    corresponden a una actividad en marcha (no a un proyecto anunciado).
    """
    total = 0
    for e in empresas:
        if e.get("empleo") is None:
            continue
        if comparable and (e.get("empleo_alcance") == "grupo" or e.get("estado") != EN_MARCHA):
            continue
        total += e["empleo"]
    return total


def empleo_anunciado(empresas):
    """Puestos que prometen los proyectos que aún no están en marcha."""
    return sum(e.get("empleo") or 0 for e in empresas if e.get("estado") != EN_MARCHA)


def por_sector(empresas):
    cuenta = Counter(e["sector"] for e in empresas)
    return [
        {"id": s, "nombre": POR_ID[s]["nombre"], "color": POR_ID[s]["color"], "n": n}
        for s, n in sorted(cuenta.items(), key=lambda kv: (-kv[1], kv[0]))
    ]


def por_municipio(empresas):
    cuenta = Counter(e["municipio"] for e in empresas)
    return [{"municipio": m, "n": n} for m, n in sorted(cuenta.items(), key=lambda kv: (-kv[1], kv[0]))]


def por_estado(empresas):
    return dict(Counter(e["estado"] for e in empresas))


def resumen(empresas):
    return {
        "fichas": len(empresas),
        "municipios": len({e["municipio"] for e in empresas}),
        "sectores": len({e["sector"] for e in empresas}),
        "empleo_comparable": empleo_declarado(empresas, comparable=True),
        "empleo_anunciado": empleo_anunciado(empresas),
        "empleo_total": empleo_declarado(empresas, comparable=False),
        "con_empleo": sum(1 for e in empresas if e.get("empleo") is not None),
        "por_sector": por_sector(empresas),
        "por_municipio": por_municipio(empresas),
        "por_estado": por_estado(empresas),
        "mayores": [
            {"id": e["id"], "nombre": e["nombre"], "empleo": e["empleo"]}
            for e in sorted(
                (x for x in empresas if x.get("empleo")),
                key=lambda x: -x["empleo"],
            )[:5]
        ],
    }
