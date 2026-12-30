#!/usr/bin/env python3
"""Valida datos/empresas.json y resume el conjunto. Sale con código 1 si algo falla."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from que_se_fabrica.esquema import cargar, validar_datos  # noqa: E402
from que_se_fabrica.estadisticas import resumen  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def main():
    datos = cargar(RAIZ / "datos" / "empresas.json")
    fallos = validar_datos(datos)
    if fallos:
        print(f"{len(fallos)} problemas en los datos:")
        for f in fallos:
            print(" -", f)
        return 1
    r = resumen(datos["empresas"])
    print(f"OK: {r['fichas']} fichas válidas en {r['municipios']} municipios y {r['sectores']} sectores.")
    print(f"Empleo publicado comparable: {r['empleo_comparable']} ({r['con_empleo']} fichas con cifra).")
    print("Por sector: " + ", ".join(f"{s['nombre']} {s['n']}" for s in r["por_sector"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
