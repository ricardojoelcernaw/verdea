import unittest
from datetime import date

from interfaces.fabrica import create_app
from servicios.huerto import ErrorValidacion, GestorHuerto
from servicios.repositorio import Repositorio

HOY = date(2026, 12, 1)


class TestGestor(unittest.TestCase):
    def setUp(self):
        self.g = GestorHuerto(Repositorio(":memory:"), hoy=lambda: HOY)
        self.bancal = self.g.crear_contenedor("Balcón", "bancal", "pleno", 4)

    def test_cp01_registrar_siembra_valida(self):
        cultivo, alertas = self.g.sembrar("tomate", self.bancal.id, "2026-11-20", 2)
        self.assertIsNotNone(cultivo.id)
        self.assertEqual(alertas, [])
        self.assertEqual(self.g.ocupacion()[self.bancal.id], 2)

    def test_cp02_alerta_por_planta_incompatible(self):
        self.g.sembrar("tomate", self.bancal.id, "2026-11-20", 1)
        _, alertas = self.g.sembrar("papa", self.bancal.id, "2026-11-25", 1)
        self.assertTrue(any("Tomate" in a for a in alertas))
        self.assertEqual(len(self.g.analizar(self.bancal.id)["problemas"]), 1)

    def test_cp03_validaciones_de_entrada(self):
        casos = [
            ("lechuga", self.bancal.id, "2026-11-20", 9),      # excede capacidad
            ("platano", self.bancal.id, "2026-11-20", 1),      # especie desconocida
            ("lechuga", self.bancal.id, "20/11/2026", 1),      # fecha mal formada
            ("lechuga", self.bancal.id, "2027-06-01", 1),      # demasiado en el futuro
            ("lechuga", 999, "2026-11-20", 1),                 # contenedor inexistente
            ("lechuga", self.bancal.id, "2026-11-20", "dos"),  # cantidad no numérica
        ]
        for caso in casos:
            with self.subTest(caso=caso), self.assertRaises(ErrorValidacion):
                self.g.sembrar(*caso)
        with self.assertRaises(ErrorValidacion):
            self.g.crear_contenedor("balcón", "maceta", "pleno", 2)   # nombre repetido
        with self.assertRaises(ErrorValidacion):
            self.g.crear_contenedor("Otro", "maceta", "neblina", 2)   # luz inválida

    def test_cp04_comparar_y_recomendar(self):
        self.assertEqual(self.g.comparar("tomate", "albahaca")["veredicto"], "compatible")
        self.assertEqual(self.g.comparar("vainita", "ajo")["veredicto"], "conflicto")
        self.assertEqual(self.g.comparar("lechuga", "ajo")["veredicto"], "neutral")
        self.assertTrue(self.g.comparar("tomate", "papa")["misma_familia"])
        self.g.sembrar("tomate", self.bancal.id, "2026-11-20", 1)
        self.assertIn("albahaca", self.g.analizar(self.bancal.id)["recomendadas"])

    def test_eliminar_contenedor_borra_sus_cultivos(self):
        self.g.sembrar("tomate", self.bancal.id, "2026-11-20", 1)
        self.g.eliminar_contenedor(self.bancal.id)
        self.assertEqual(self.g.siembras(), [])


class TestWeb(unittest.TestCase):
    def setUp(self):
        self.app = create_app(":memory:")
        self.cliente = self.app.test_client()

    def test_todas_las_paginas_responden(self):
        for ruta in ("/", "/contenedores", "/cultivos", "/compatibilidad?a=tomate&b=papa",
                     "/calendario?dias=30", "/conocimiento?especie=lechuga", "/salud"):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.cliente.get(ruta).status_code, 200)

    def test_formulario_muestra_error_de_validacion(self):
        r = self.cliente.post("/contenedores", data={"nombre": "X", "tipo": "maceta", "luz": "pleno", "capacidad": "3"})
        self.assertIn("entre 2 y 40", r.get_data(as_text=True))

    def test_formulario_crea_contenedor(self):
        r = self.cliente.post("/contenedores", follow_redirects=True,
                              data={"nombre": "Azotea", "tipo": "bancal", "luz": "pleno", "capacidad": "8"})
        self.assertIn("Azotea", r.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
