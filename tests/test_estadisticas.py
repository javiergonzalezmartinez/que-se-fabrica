import pathlib
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from que_se_fabrica.esquema import cargar  # noqa: E402
from que_se_fabrica.estadisticas import (  # noqa: E402
    EN_MARCHA,
    empleo_anunciado,
    empleo_declarado,
    por_municipio,
    por_sector,
    resumen,
)

EMPRESAS = cargar(RAIZ / "datos" / "empresas.json")["empresas"]


class TestEstadisticas(unittest.TestCase):
    def test_empleo_comparable_excluye_grupos(self):
        total = empleo_declarado(EMPRESAS, comparable=True)
        ampliado = empleo_declarado(EMPRESAS, comparable=False)
        self.assertLess(total, ampliado)
        grupo = sum(e["empleo"] for e in EMPRESAS if e.get("empleo") and e["empleo_alcance"] == "grupo")
        self.assertEqual(ampliado - total, grupo + empleo_anunciado(EMPRESAS))

    def test_el_empleo_prometido_no_cuenta_como_empleo(self):
        base = {"empleo": 50, "empleo_alcance": "empresa"}
        proyecto = [dict(base, estado="en proyecto")]
        self.assertEqual(empleo_declarado(proyecto, comparable=True), 0)
        self.assertEqual(empleo_anunciado(proyecto), 50)
        self.assertEqual(empleo_declarado([dict(base, estado=EN_MARCHA)], comparable=True), 50)

    def test_por_sector_suma_el_total(self):
        self.assertEqual(sum(s["n"] for s in por_sector(EMPRESAS)), len(EMPRESAS))

    def test_por_municipio_suma_el_total(self):
        self.assertEqual(sum(m["n"] for m in por_municipio(EMPRESAS)), len(EMPRESAS))

    def test_resumen_coherente(self):
        r = resumen(EMPRESAS)
        self.assertEqual(r["fichas"], len(EMPRESAS))
        self.assertGreaterEqual(r["empleo_total"], r["empleo_comparable"])
        self.assertLessEqual(r["con_empleo"], r["fichas"])
        self.assertEqual(len(r["mayores"]), min(5, r["con_empleo"]))
        self.assertEqual(r["mayores"][0]["empleo"], max(e["empleo"] for e in EMPRESAS if e.get("empleo")))

    def test_sectores_ordenados_por_cuenta(self):
        cuentas = [s["n"] for s in por_sector(EMPRESAS)]
        self.assertEqual(cuentas, sorted(cuentas, reverse=True))


if __name__ == "__main__":
    unittest.main()
