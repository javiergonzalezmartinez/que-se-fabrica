import pathlib
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from que_se_fabrica.geo import centro, distancia_km, en_bbox, mas_cercana  # noqa: E402
from que_se_fabrica.sectores import BBOX  # noqa: E402


class TestGeo(unittest.TestCase):
    def test_distancia_conocida(self):
        # Talavera de la Reina - Madrid: unos 110 km en línea recta.
        d = distancia_km(39.9633, -4.8306, 40.4168, -3.7038)
        self.assertAlmostEqual(d, 115, delta=10)

    def test_distancia_cero(self):
        self.assertAlmostEqual(distancia_km(39.96, -4.83, 39.96, -4.83), 0.0, places=6)

    def test_bbox(self):
        self.assertTrue(en_bbox(39.9633, -4.8306, BBOX))
        self.assertFalse(en_bbox(40.4168, -3.7038, BBOX))

    def test_centro(self):
        lat, lon = centro([{"lat": 40.0, "lon": -4.0}, {"lat": 39.0, "lon": -5.0}])
        self.assertAlmostEqual(lat, 39.5)
        self.assertAlmostEqual(lon, -4.5)

    def test_mas_cercana(self):
        items = [
            {"id": "lejos", "lat": 39.80, "lon": -4.60},
            {"id": "cerca", "lat": 39.96, "lon": -4.83},
        ]
        elegida, d = mas_cercana(items, 39.9633, -4.8306)
        self.assertEqual(elegida["id"], "cerca")
        self.assertLess(d, 1)


if __name__ == "__main__":
    unittest.main()
