"""Pruebas de identificación, diagnóstico, exploración y diario (CP05–CP08)."""
import unittest
from datetime import date

from interfaces.fabrica import create_app
from modelos.observacion import Observacion
from servicios import diario
from servicios import explorador as ex
from servicios.catalogo import CATALOGO
from servicios.fichas import FICHAS
from servicios.huerto import ErrorValidacion, GestorHuerto, hoy_en_lima
from servicios.repositorio import Repositorio

HOY = date(2026, 12, 1)


class TestFuncional(unittest.TestCase):
    def test_normalizar_quita_tildes(self):
        self.assertEqual(ex.normalizar("  Ají Amarillo "), "aji amarillo")

    def test_buscar_por_nombre_cientifico_y_filtros(self):
        nombres = [e.clave for e in ex.buscar_especies(CATALOGO.values(), FICHAS, texto="solanum")]
        self.assertEqual(sorted(nombres), ["papa", "tomate"])
        sombra = ex.buscar_especies(CATALOGO.values(), FICHAS, luz="sombra", orden="rapida")
        self.assertTrue(all("sombra" in e.luz for e in sombra))
        self.assertEqual([e.dias_cosecha for e in sombra], sorted(e.dias_cosecha for e in sombra))

    def test_agrupar_por_familia_cubre_todo_el_catalogo(self):
        grupos = ex.agrupar_por_familia(CATALOGO.values())
        self.assertEqual(sum(len(m) for _, m in grupos), len(CATALOGO))
        self.assertEqual(len({f for f, _ in grupos}), len(grupos))

    def test_contar_coincidencias_con_reduce(self):
        conteo = ex.contar_coincidencias([{"a", "b"}, {"b"}, {"b", "c"}])
        self.assertEqual(conteo["b"], 3)
        self.assertEqual(conteo["a"], 1)

    def test_cosecha_por_especie(self):
        obs = [Observacion(1, HOY, "lechuga", "cosecha", "x", 100),
               Observacion(2, HOY, "lechuga", "cosecha", "y", 50),
               Observacion(3, HOY, "tomate", "cosecha", "z", 300),
               Observacion(4, HOY, "tomate", "nota", "w")]
        self.assertEqual(diario.cosecha_por_especie(obs), [("tomate", 300), ("lechuga", 150)])
        self.assertEqual(diario.conteo_por_tipo(obs)["cosecha"], 3)


class TestGestorExplorar(unittest.TestCase):
    def setUp(self):
        self.g = GestorHuerto(Repositorio(":memory:"), hoy=lambda: HOY)

    def test_cp05_identificar_planta_por_rasgos(self):
        resultados = self.g.identificar({"parte": "bulbo", "aroma": "si", "flor": "blanca", "hoja": "cinta"})
        self.assertEqual({r.clave for r in resultados if r.puntaje == 100}, {"ajo", "cebolla"})
        self.assertEqual(resultados[0].coincidencias, 4)
        with self.assertRaises(ErrorValidacion):
            self.g.identificar({"parte": "inventado"})

    def test_cp06_diagnosticar_plaga_por_sintomas(self):
        resultados = self.g.diagnosticar(["agujeros", "baba"])
        self.assertEqual(resultados[0].clave, "caracol")
        self.assertEqual(resultados[0].puntaje, 100)
        # Filtrar por especie descarta plagas que no la atacan (el oídio no afecta a la lechuga)
        filtrado = self.g.diagnosticar(["polvo_blanco"], "lechuga")
        self.assertNotIn("oidio", [r.clave for r in filtrado])
        for sintomas in ([], ["desconocido"]):
            with self.assertRaises(ErrorValidacion):
                self.g.diagnosticar(sintomas)

    def test_cp07_regla_vulnerable_sugiere_planta_aliada(self):
        maceta = self.g.crear_contenedor("Maceta", "maceta", "pleno", 4)
        self.g.sembrar("lechuga", maceta.id, "2026-11-20", 1)
        vulnerables = {(x, p): ys for x, p, ys in self.g.analizar(maceta.id)["vulnerables"]}
        self.assertIn("culantro", vulnerables[("lechuga", "pulgon")])
        # Al sembrar cebolla (ahuyenta el pulgón) la lechuga queda protegida
        self.g.sembrar("cebolla", maceta.id, "2026-11-20", 1)
        vulnerables = {(x, p) for x, p, _ in self.g.analizar(maceta.id)["vulnerables"]}
        self.assertNotIn(("lechuga", "pulgon"), vulnerables)

    def test_cp08_registrar_observacion_y_validaciones(self):
        obs = self.g.registrar_observacion("2026-11-30", "tomate", "cosecha", "Diez tomatitos", "250")
        self.assertIsNotNone(obs.id)
        self.assertEqual(self.g.diario()["gramos"], 250)
        casos = [
            ("2026-12-05", "tomate", "nota", "futuro", 0, ""),        # fecha futura
            ("2026-11-30", "mango", "nota", "no existe", 0, ""),      # especie fuera del catálogo
            ("2026-11-30", "tomate", "cosecha", "sin peso", 0, ""),   # cosecha sin gramos
            ("2026-11-30", "tomate", "nota", "ok", 0, ""),            # nota muy corta
            ("2026-11-30", "tomate", "plaga", "rara", 0, "dragon"),   # plaga desconocida
        ]
        for fecha, especie, tipo, nota, gramos, plaga in casos:
            with self.subTest(nota=nota), self.assertRaises(ErrorValidacion):
                self.g.registrar_observacion(fecha, especie, tipo, nota, gramos, plaga)

    def test_ficha_de_especie(self):
        ficha = self.g.ficha("tomate")
        self.assertIn("albahaca", ficha["relaciones"]["amigas"])
        self.assertIn("mosca_blanca", ficha["plagas"])
        self.assertEqual(ficha["aliadas"]["mosca_blanca"], ["albahaca"])


class TestWebExplorar(unittest.TestCase):
    def setUp(self):
        self.cliente = create_app(":memory:").test_client()

    def test_paginas_nuevas_responden(self):
        for ruta in ("/identificar?parte=fruto&flor=amarilla", "/especies?q=aji&orden=riego", "/especies/ajo",
                     "/familias", "/plagas?s=galerias", "/plagas/oidio", "/huerto", "/diario?tipo=cosecha",
                     "/acerca", "/api/especies", "/api/especies/tomate", "/api/identificar?parte=hoja"):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.cliente.get(ruta).status_code, 200)

    def test_rutas_inexistentes_devuelven_404(self):
        self.assertEqual(self.cliente.get("/especies/mango").status_code, 404)
        self.assertEqual(self.cliente.get("/plagas/dragon").status_code, 404)
        self.assertEqual(self.cliente.get("/api/especies/mango").status_code, 404)

    def test_api_identificar(self):
        datos = self.cliente.get("/api/identificar?parte=tuberculo").get_json()
        self.assertEqual(datos[0]["clave"], "papa")
        self.assertEqual(self.cliente.get("/api/identificar").status_code, 400)

    def test_formulario_de_diario(self):
        r = self.cliente.post("/diario", follow_redirects=True, data={
            "tipo": "floracion", "especie": "pepino", "fecha": hoy_en_lima().isoformat(), "nota": "Primeras flores"})
        self.assertIn("Primeras flores", r.get_data(as_text=True))
