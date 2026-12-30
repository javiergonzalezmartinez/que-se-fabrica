import hashlib
import json
import pathlib
import re
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from que_se_fabrica.demo import RECURSOS, construir, fuentes  # noqa: E402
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
        construido = construir(*fuentes())
        self.assertEqual(self.datos, json.loads(json.dumps(construido)), "falta ejecutar scripts/generar_demo.py")

    def test_enlaces_de_osm_con_su_tipo(self):
        tipos = {el["osm_id"]: el["osm_tipo"] for el in self.osm}
        enlazadas = [e for e in self.datos["empresas"] if e["osm_id"]]
        self.assertGreater(len(enlazadas), 5)
        for e in enlazadas:
            self.assertEqual(e["osm_url"], f"https://www.openstreetmap.org/{tipos[e['osm_id']]}/{e['osm_id']}")

    def test_la_pagina_pide_la_version_actual_de_cada_recurso(self):
        html = (DOCS / "index.html").read_text(encoding="utf-8")
        for nombre in RECURSOS:
            marca = hashlib.sha256((DOCS / nombre).read_bytes()).hexdigest()[:8]
            self.assertIn(f"{nombre}?v={marca}", html, "falta ejecutar scripts/generar_demo.py")

    def test_los_ficheros_que_pide_la_pagina_existen(self):
        html = (DOCS / "index.html").read_text(encoding="utf-8")
        css = (DOCS / "estilos.css").read_text(encoding="utf-8")
        rutas = re.findall(r'(?:src|href)="((?!https?:|#)[^"?]+)', html) + re.findall(r'url\("(lib/[^"]+)"\)', css)
        for ruta in rutas:
            # GitHub Pages genera METODOLOGIA.html a partir de METODOLOGIA.md.
            fichero = DOCS / (ruta.replace(".html", ".md") if ruta == "METODOLOGIA.html" else ruta)
            self.assertTrue(fichero.exists(), ruta)

    def test_cada_foto_existe_y_no_sobra_ninguna(self):
        pedidas = {f["src"] for e in self.datos["empresas"] for f in e["fotos"]}
        self.assertGreater(len(pedidas), 25)
        esperadas = {n for src in pedidas for n in (f"{src}.jpg", f"{src}-p.jpg")}
        self.assertEqual(esperadas, {p.name for p in (DOCS / "fotos").iterdir()})

    def test_cada_nave_de_osm_tiene_su_contorno(self):
        tipos = {el["osm_id"]: el["osm_tipo"] for el in self.osm}
        for e in self.empresas:
            vias = [s for s in [e] + e["centros"] if tipos.get(s["osm_id"]) == "way"]
            publicada = next(d for d in self.datos["empresas"] if d["id"] == e["id"])
            self.assertEqual(len(publicada["contornos"]), len(vias), e["id"])

    def test_el_readme_da_las_cifras_actuales(self):
        r = self.datos["resumen"]
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        miles = f"{r['empleo_comparable']:,}".replace(",", ".")
        self.assertIn(f"**{r['fichas']} fichas contrastadas**", readme)
        self.assertIn(f"**{len(self.datos['osm'])} instalaciones**", readme)
        self.assertIn(f"| {miles} |", readme)

    def test_la_metodologia_cita_todas_las_fichas(self):
        doc = (DOCS / "METODOLOGIA.md").read_text(encoding="utf-8")
        filas = [l for l in doc.split("## 6.")[1].splitlines() if l.startswith("| ")][2:]
        self.assertEqual(sorted(l.split("|")[1].strip() for l in filas), sorted(e["nombre"] for e in self.empresas))

    def test_estan_todas_las_fichas(self):
        nombres = {e["nombre"] for e in self.datos["empresas"]}
        for e in self.empresas:
            self.assertIn(e["nombre"], nombres)

    def test_cada_ficha_tiene_sector_con_color(self):
        colores = {s["id"]: s["color"] for s in self.datos["sectores"]}
        for e in self.datos["empresas"]:
            self.assertIn(e["sector"], colores)
            self.assertRegex(colores[e["sector"]], r"^#[0-9a-f]{6}$")
        for s in self.datos["sectores"]:
            self.assertRegex(s["icono"], r"^M[\dMLHVAZCSmlhvazcs ,.\-]+$", s["id"])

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
