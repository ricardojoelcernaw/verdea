import unittest

from logica.base_huerto import con_huerto, construir_base
from logica.motor import BaseConocimiento, Var, unificar
from modelos.contenedor import Bancal, Maceta
from modelos.cultivo import Cultivo
from servicios.catalogo import ANTAGONISTAS, CATALOGO, COMPANERAS
from datetime import date

X, Y, Z = Var("X"), Var("Y"), Var("Z")


class TestMotor(unittest.TestCase):
    def test_unificacion_basica(self):
        self.assertEqual(unificar(("p", X, "b"), ("p", "a", Y), {}), {X: "a", Y: "b"})
        self.assertIsNone(unificar(("p", "a"), ("p", "b"), {}))

    def test_regla_transitiva_con_backtracking(self):
        base = BaseConocimiento()
        base.hecho("padre", "ana", "luis")
        base.hecho("padre", "luis", "sofia")
        base.regla(("abuelo", X, Z), ("padre", X, Y), ("padre", Y, Z))
        self.assertEqual(base.consultar("abuelo", "ana", Var("Q")), [{"Q": "sofia"}])

    def test_negacion_como_fallo(self):
        base = BaseConocimiento()
        base.hecho("planta", "a")
        base.hecho("planta", "b")
        base.hecho("seca", "a")
        base.regla(("viva", X), ("planta", X), ("no", ("seca", X)))
        self.assertEqual(base.consultar("viva", X), [{"X": "b"}])

    def test_hecho_con_variable_es_rechazado(self):
        with self.assertRaises(ValueError):
            BaseConocimiento().hecho("p", X)


class TestBaseHuerto(unittest.TestCase):
    def setUp(self):
        self.base = construir_base(CATALOGO, COMPANERAS, ANTAGONISTAS)

    def test_compatibilidad_es_simetrica(self):
        self.assertTrue(self.base.existe("compatible", "tomate", "albahaca"))
        self.assertTrue(self.base.existe("compatible", "albahaca", "tomate"))
        self.assertTrue(self.base.existe("conflicto", "papa", "tomate"))
        self.assertFalse(self.base.existe("compatible", "tomate", "papa"))

    def test_problemas_y_recomendaciones_en_contenedor(self):
        bancal = Bancal(1, "Bancal", "pleno", 10)
        maceta = Maceta(2, "Maceta", "sombra", 2)
        hoy = date(2026, 12, 1)
        cultivos = [Cultivo(1, "tomate", 1, hoy, 1), Cultivo(2, "papa", 1, hoy, 1),
                    Cultivo(3, "tomate", 2, hoy, 1)]
        base = con_huerto(self.base, [bancal, maceta], cultivos)

        self.assertTrue(base.existe("problema", 1, "tomate", "papa"))
        self.assertTrue(base.existe("luz_inadecuada", 2, "tomate"))
        recomendadas = {r["Z"] for r in base.consultar("recomendada", 1, Z)}
        self.assertIn("albahaca", recomendadas)
        self.assertNotIn("pepino", recomendadas)  # choca con tomate y papa
        # la base estática no se modificó al agregar el huerto
        self.assertFalse(self.base.existe("en", 1, "tomate"))


if __name__ == "__main__":
    unittest.main()
