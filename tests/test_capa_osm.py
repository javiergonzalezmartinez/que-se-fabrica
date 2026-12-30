import pathlib
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from que_se_fabrica.capa_osm import DESCARTADAS, es_suelo_o_servicio, preparar, sector_inferido  # noqa: E402
from que_se_fabrica.esquema import cargar  # noqa: E402

OSM = cargar(RAIZ / "datos" / "osm_industrial.json")["elementos"]
EMPRESAS = cargar(RAIZ / "datos" / "empresas.json")["empresas"]


class TestClasificacion(unittest.TestCase):
    def test_ceramica(self):
        self.assertEqual(sector_inferido("Fábrica de Cerámica Artística Moderna"), "ceramica")
        self.assertEqual(sector_inferido("Azulejos Indigar"), "ceramica")

    def test_construccion(self):
        self.assertEqual(sector_inferido("Mármoles y Granitos Alfredo Herrero"), "construccion")
        self.assertEqual(sector_inferido("Áridos del Alberche"), "construccion")

    def test_alimentacion(self):
        self.assertEqual(sector_inferido("Comagra de Congelación"), "alimentacion")

    def test_mismo_criterio_que_las_fichas(self):
        # Piensos y almazaras son agroindustria; vino y agua, bebidas (ver sectores.py).
        self.assertEqual(sector_inferido("Piensos Robledo"), "agroindustria")
        self.assertEqual(sector_inferido("Cooperativa de Aceite San Sebastián"), "agroindustria")
        self.assertEqual(sector_inferido("Bodegas Osborne"), "bebidas")
        self.assertEqual(sector_inferido("Planta Embotelladora de Agua Mineral"), "bebidas")
        self.assertEqual(sector_inferido("Cooperativa Vitivinívola Santísimo Cristo"), "bebidas")

    def test_energia(self):
        self.assertEqual(sector_inferido("Central hidroeléctrica de Azután"), "energia")
        self.assertEqual(sector_inferido("Planta Solar Pepino 20"), "energia")

    def test_metal(self):
        self.assertEqual(sector_inferido("ALUM Perfiles de aluminio"), "metal-mecanica")

    def test_producto_de_osm_manda(self):
        self.assertEqual(sector_inferido("Pistake", {"product": "pistachio"}), "agroindustria")
        self.assertEqual(sector_inferido("Sin nombre claro", {"product": "bricks"}), "construccion")

    def test_sin_pistas(self):
        self.assertEqual(sector_inferido("Ampuero Grupo Industrial 10"), "otros")

    def test_suelo_y_servicios(self):
        self.assertTrue(es_suelo_o_servicio("Polígono Industrial Torrehierro"))
        self.assertTrue(es_suelo_o_servicio("Área Industrial Mercado Nacional de Ganado"))
        self.assertTrue(es_suelo_o_servicio("Sector 6 - P.I. Soto de Cazalegas"))
        self.assertFalse(es_suelo_o_servicio("Schreiber Foods"))


class TestCapa(unittest.TestCase):
    def setUp(self):
        self.capa, self.emparejados = preparar(OSM, EMPRESAS)

    def test_no_hay_suelo_industrial(self):
        for o in self.capa:
            self.assertFalse(es_suelo_o_servicio(o["nombre"]), o["nombre"])

    def test_todo_dentro_del_radio(self):
        for o in self.capa:
            self.assertLessEqual(o["distancia_km"], 30.0)

    def test_no_duplica_fichas_verificadas(self):
        ids = {o["osm_id"] for o in self.capa}
        for osm_id in self.emparejados.values():
            self.assertNotIn(osm_id, ids)

    def test_los_otros_centros_no_salen_dos_veces(self):
        ids = {o["osm_id"] for o in self.capa}
        for e in EMPRESAS:
            for sitio in [e] + e["centros"]:
                self.assertNotIn(sitio["osm_id"], ids, e["id"])

    def test_no_sale_lo_que_la_foto_desmiente(self):
        self.assertFalse(set(DESCARTADAS) & {o["osm_id"] for o in self.capa})

    def test_empareja_las_conocidas(self):
        self.assertIn("schutz-cazalegas", self.emparejados)
        self.assertIn("agua-doy", self.emparejados)

    def test_dos_naves_vecinas_no_se_confunden(self):
        # Franpesa y ALUM están a 14 m: solo la primera tiene ficha.
        self.assertEqual(self.emparejados["franpesa"], 13112014274)
        self.assertIn("ALUM Perfiles de aluminio", {o["nombre"] for o in self.capa})

    def test_cada_elemento_tiene_municipio(self):
        for o in self.capa:
            self.assertTrue(o["municipio"], o["nombre"])

    def test_cada_elemento_tiene_sector_valido(self):
        from que_se_fabrica.sectores import POR_ID

        for o in self.capa:
            self.assertIn(o["sector"], POR_ID, o["nombre"])


if __name__ == "__main__":
    unittest.main()
