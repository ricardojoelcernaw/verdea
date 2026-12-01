import unittest
from datetime import date, timedelta

from modelos.contenedor import Bancal, Maceta
from modelos.cultivo import Cultivo
from servicios import calendario as cal
from servicios.catalogo import CATALOGO


def siembra(especie, contenedor, sembrado, cantidad=1):
    return cal.Siembra(Cultivo(1, especie, contenedor.id, sembrado, cantidad), CATALOGO[especie], contenedor)


class TestCalendario(unittest.TestCase):
    def test_maceta_y_verano_riegan_mas_seguido(self):
        tomate = CATALOGO["tomate"]
        bancal, maceta = Bancal(1, "Bancal", "pleno", 5), Maceta(2, "Maceta", "pleno", 5)
        self.assertLessEqual(cal.intervalo_riego(tomate, maceta, 1), cal.intervalo_riego(tomate, bancal, 1))
        self.assertLess(cal.intervalo_riego(tomate, bancal, 1), cal.intervalo_riego(tomate, bancal, 7))

    def test_aromatica_riega_menos_que_hortaliza_de_fruto(self):
        bancal = Bancal(1, "Bancal", "pleno", 5)
        # misma base (3 días): la aromática (polimorfismo: factor_riego 1.3) espacia más el riego
        self.assertGreater(cal.intervalo_riego(CATALOGO["perejil"], bancal, 7),
                           cal.intervalo_riego(CATALOGO["zanahoria"], bancal, 7))

    def test_fechas_de_riego_respetan_intervalo_y_ventana(self):
        hoy = date(2026, 12, 1)
        s = siembra("lechuga", Bancal(1, "Bancal", "pleno", 5), hoy - timedelta(days=10))
        fechas = list(cal.fechas_de_riego(s, hoy, 14))
        paso = cal.intervalo_riego(s.especie, s.contenedor, 12)
        self.assertTrue(all(hoy <= f < hoy + timedelta(days=14) for f in fechas))
        self.assertTrue(all((b - a).days == paso for a, b in zip(fechas, fechas[1:])))

    def test_cosecha_progreso_y_litros(self):
        hoy = date(2026, 12, 1)
        s = siembra("rabanito", Bancal(1, "Bancal", "pleno", 5), hoy - timedelta(days=14), cantidad=4)
        self.assertEqual(cal.fecha_cosecha(s), hoy + timedelta(days=14))
        self.assertAlmostEqual(cal.progreso(s, hoy), 0.5)
        tareas = cal.tareas_del_periodo([s], hoy, 30)
        self.assertEqual([t.tipo for t in tareas].count("cosecha"), 1)
        self.assertEqual(cal.litros_totales(tareas),
                         round(sum(t.litros for t in tareas), 2))


if __name__ == "__main__":
    unittest.main()
