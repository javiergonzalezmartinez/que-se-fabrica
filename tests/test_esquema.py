import copy
import datetime
import pathlib
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from que_se_fabrica.esquema import cargar, fecha_valida, validar_datos, validar_empresa  # noqa: E402

DATOS = cargar(RAIZ / "datos" / "empresas.json")


class TestDatosReales(unittest.TestCase):
    def test_el_conjunto_publicado_es_valido(self):
        self.assertEqual(validar_datos(DATOS), [])

    def test_hay_fichas_suficientes(self):
        self.assertGreaterEqual(len(DATOS["empresas"]), 15)

    def test_ids_unicos(self):
        ids = [e["id"] for e in DATOS["empresas"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_todas_las_fichas_tienen_fuente_https(self):
        for e in DATOS["empresas"]:
            for f in e["fuentes"]:
                self.assertTrue(f["url"].startswith("https://"), f"{e['id']}: {f['url']}")

    def test_cada_municipio_aparece_con_su_nombre(self):
        for e in DATOS["empresas"]:
            self.assertTrue(e["municipio"].strip())
            self.assertFalse(e["municipio"].endswith("."), e["municipio"])


class TestValidacionDetectaErrores(unittest.TestCase):
    def _base(self):
        return copy.deepcopy(DATOS["empresas"][0])

    def test_sector_inventado(self):
        e = self._base()
        e["sector"] = "astillero"
        self.assertTrue(any("sector desconocido" in f for f in validar_empresa(e)))

    def test_sin_fuentes(self):
        e = self._base()
        e["fuentes"] = []
        self.assertTrue(any("al menos una fuente" in f for f in validar_empresa(e)))

    def test_coordenadas_fuera_de_la_comarca(self):
        e = self._base()
        e["lat"], e["lon"] = 40.4168, -3.7038  # Madrid
        self.assertTrue(any("fuera de la comarca" in f for f in validar_empresa(e)))

    def test_sin_decir_como_se_ha_situado(self):
        e = self._base()
        e["ubicacion_como"] = " "
        self.assertTrue(any("ubicacion_como" in f for f in validar_empresa(e)))

    def test_centro_fuera_de_la_comarca(self):
        e = self._base()
        e["centros"] = [{"nombre": "Noblejas", "municipio": "Noblejas", "lat": 39.98, "lon": -3.44, "precision": "calle"}]
        self.assertTrue(any("centro fuera" in f for f in validar_empresa(e)))

    def test_producto_sin_dibujo(self):
        e = self._base()
        e["en_breve"] = "submarinos"
        self.assertTrue(any("falta el dibujo" in f for f in validar_empresa(e)))

    def test_empleo_negativo(self):
        e = self._base()
        e["empleo"] = -3
        e["empleo_alcance"] = "empresa"
        self.assertTrue(any("empleo" in f for f in validar_empresa(e)))

    def test_fuente_sin_https(self):
        e = self._base()
        e["fuentes"] = [{"titulo": "x", "url": "http://ejemplo.com"}]
        self.assertTrue(any("URL no válida" in f for f in validar_empresa(e)))

    def test_fechas(self):
        hoy = datetime.date(2026, 12, 30)
        for buena in ("2021", "2026-06", "2026-12-30"):
            self.assertTrue(fecha_valida(buena, hoy), buena)
        for mala in ("2027-01-15", "2026-13", "2026-02-30", "ayer", ""):
            self.assertFalse(fecha_valida(mala, hoy), mala)

    def test_fecha_de_datos_en_el_futuro(self):
        datos = copy.deepcopy(DATOS)
        datos["meta"]["actualizado"] = "2999-01-01"
        self.assertTrue(any("actualizado" in f for f in validar_datos(datos)))

    def test_en_breve_demasiado_largo(self):
        e = self._base()
        e["en_breve"] = "yogur y postres lácteos de marca blanca"
        self.assertTrue(any("en_breve" in f for f in validar_empresa(e)))

    def test_id_duplicado(self):
        datos = copy.deepcopy(DATOS)
        datos["empresas"].append(copy.deepcopy(datos["empresas"][0]))
        self.assertTrue(any("duplicado" in f for f in validar_datos(datos)))


if __name__ == "__main__":
    unittest.main()
