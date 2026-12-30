import json
import pathlib
import re
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from que_se_fabrica.demo import construir  # noqa: E402
from que_se_fabrica.esquema import cargar  # noqa: E402

DOCS = RAIZ / "docs"


def leer_datos_js():
    texto = (DOCS / "datos.js").read_text(encoding="utf-8")
    return json.loads(texto.split("window.QSF = ", 1)[1].rstrip(";\n"))


class TestDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datos = leer_datos_js()
        cls.empresas = cargar(RAIZ / "datos" / "empresas.json")["empresas"]
        cls.osm = cargar(RAIZ / "datos" / "osm_industrial.json")["elementos"]

    def test_datos_js_coincide_con_las_fuentes(self):
        self.assertEqual(len(self.datos["empresas"]), len(self.empresas))
        construido = construir(cargar(RAIZ / "datos" / "empresas.json"), cargar(RAIZ / "datos" / "osm_industrial.json"))
        self.assertEqual(len(self.datos["osm"]), len(construido["osm"]))

    def test_estan_todas_las_fichas(self):
        nombres = {e["nombre"] for e in self.datos["empresas"]}
        for e in self.empresas:
            self.assertIn(e["nombre"], nombres)

    def test_cada_ficha_tiene_sector_con_color(self):
        colores = {s["id"]: s["color"] for s in self.datos["sectores"]}
        for e in self.datos["empresas"]:
            self.assertIn(e["sector"], colores)
            self.assertRegex(colores[e["sector"]], r"^#[0-9a-f]{6}$")

    def test_resumen_cuadra(self):
        r = self.datos["resumen"]
        self.assertEqual(r["fichas"], len(self.datos["empresas"]))
        self.assertEqual(sum(s["n"] for s in r["por_sector"]), r["fichas"])

    def test_html_referencia_los_recursos(self):
        html = (DOCS / "index.html").read_text(encoding="utf-8")
        for recurso in ("datos.js", "filtros.js", "app.js", "estilos.css"):
            self.assertIn(recurso, html)
        self.assertIn("leaflet", html)
        self.assertIn('lang="es"', html)

    def test_app_usa_los_filtros_probados(self):
        app = (DOCS / "app.js").read_text(encoding="utf-8")
        self.assertIn("F.filtrar(", app)
        self.assertIn("F.contarEmpleo(", app)

    def test_no_hay_placeholders_sin_sustituir(self):
        for nombre in ("index.html", "app.js", "filtros.js", "estilos.css"):
            texto = (DOCS / nombre).read_text(encoding="utf-8")
            self.assertNotRegex(texto, r"\b(TODO|FIXME|XXX)\b|lorem ipsum", nombre)

    def test_coordenadas_dentro_del_bbox(self):
        sur, oeste, norte, este = self.datos["meta"]["bbox"]
        for e in self.datos["empresas"]:
            self.assertTrue(sur <= e["lat"] <= norte, e["id"])
            self.assertTrue(oeste <= e["lon"] <= este, e["id"])


if __name__ == "__main__":
    unittest.main()
