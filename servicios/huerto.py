"""Servicio principal: une persistencia (POO), lógica y cálculos funcionales."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Callable
from zoneinfo import ZoneInfo

from logica.base_huerto import con_huerto, construir_base
from logica.motor import Var
from modelos.contenedor import Contenedor, crear_contenedor
from modelos.cultivo import Cultivo
from servicios import calendario as cal
from servicios.catalogo import ANTAGONISTAS, CATALOGO, COMPANERAS
from servicios.repositorio import Repositorio


class ErrorValidacion(ValueError):
    """Error de datos ingresados por el usuario (se muestra en el formulario)."""


def hoy_en_lima() -> date:
    return datetime.now(ZoneInfo("America/Lima")).date()


def _pares_unicos(respuestas: list[dict], a: str, b: str) -> list[tuple[str, str]]:
    """(X, Y) y (Y, X) representan la misma relación: se deja una sola."""
    vistos = {frozenset((r[a], r[b])) for r in respuestas}
    return sorted(tuple(sorted(par)) for par in vistos)


class GestorHuerto:
    def __init__(self, repo: Repositorio, hoy: Callable[[], date] = hoy_en_lima) -> None:
        self.repo = repo
        self.hoy = hoy
        self.catalogo = CATALOGO
        self.base = construir_base(CATALOGO, COMPANERAS, ANTAGONISTAS)

    # --- Contenedores ----------------------------------------------------
    def contenedores(self) -> list[Contenedor]:
        return self.repo.listar_contenedores()

    def contenedor(self, contenedor_id: int) -> Contenedor:
        encontrado = next((c for c in self.contenedores() if c.id == contenedor_id), None)
        if encontrado is None:
            raise ErrorValidacion("El contenedor no existe.")
        return encontrado

    def crear_contenedor(self, nombre: str, tipo: str, luz: str, capacidad) -> Contenedor:
        try:
            capacidad = int(capacidad)
        except (TypeError, ValueError):
            raise ErrorValidacion("La capacidad debe ser un número entero.") from None
        try:
            nuevo = crear_contenedor(tipo, id=None, nombre=nombre, luz=luz, capacidad=capacidad)
        except ValueError as error:
            raise ErrorValidacion(str(error)) from error
        if any(c.nombre.lower() == nuevo.nombre.lower() for c in self.contenedores()):
            raise ErrorValidacion("Ya tienes un contenedor con ese nombre.")
        nuevo.id = self.repo.guardar_contenedor(nuevo)
        return nuevo

    def eliminar_contenedor(self, contenedor_id: int) -> None:
        if not self.repo.eliminar_contenedor(contenedor_id):
            raise ErrorValidacion("El contenedor no existe.")

    def ocupacion(self) -> Counter:
        """Plantas sembradas por contenedor: {contenedor_id: cantidad}."""
        ocupacion: Counter = Counter()
        for c in self.repo.listar_cultivos():
            ocupacion[c.contenedor_id] += c.cantidad
        return ocupacion

    # --- Cultivos --------------------------------------------------------
    def siembras(self) -> list[cal.Siembra]:
        por_id = {c.id: c for c in self.contenedores()}
        return [
            cal.Siembra(c, self.catalogo[c.especie], por_id[c.contenedor_id])
            for c in self.repo.listar_cultivos()
            if c.especie in self.catalogo and c.contenedor_id in por_id
        ]

    def sembrar(self, especie: str, contenedor_id, fecha: str, cantidad, notas: str = "") -> tuple[Cultivo, list[str]]:
        """Registra una siembra validando datos. Devuelve el cultivo y alertas lógicas."""
        if especie not in self.catalogo:
            raise ErrorValidacion("Elige una especie del catálogo.")
        try:
            contenedor_id = int(contenedor_id)
            cantidad = int(cantidad)
        except (TypeError, ValueError):
            raise ErrorValidacion("Contenedor y cantidad deben ser números.") from None
        contenedor = self.contenedor(contenedor_id)
        try:
            fecha_siembra = date.fromisoformat(fecha)
        except (TypeError, ValueError):
            raise ErrorValidacion("La fecha no es válida (usa AAAA-MM-DD).") from None
        hoy = self.hoy()
        if fecha_siembra > hoy + timedelta(days=60):
            raise ErrorValidacion("Solo puedes planificar siembras hasta 60 días adelante.")
        if fecha_siembra < hoy - timedelta(days=365):
            raise ErrorValidacion("La fecha de siembra es de hace más de un año.")
        libre = contenedor.espacio_libre(self.ocupacion()[contenedor_id])
        if not 1 <= cantidad <= libre:
            raise ErrorValidacion(f"Cantidad inválida: en «{contenedor.nombre}» quedan {libre} espacios.")
        notas = (notas or "").strip()[:200]

        alertas = self.alertas_para(especie, contenedor)
        cultivo = Cultivo(None, especie, contenedor_id, fecha_siembra, cantidad, notas)
        return replace(cultivo, id=self.repo.guardar_cultivo(cultivo)), alertas

    def eliminar_cultivo(self, cultivo_id: int) -> None:
        if not self.repo.eliminar_cultivo(cultivo_id):
            raise ErrorValidacion("El cultivo no existe.")

    # --- Razonamiento lógico ----------------------------------------------
    def _base_actual(self):
        return con_huerto(self.base, self.contenedores(), self.repo.listar_cultivos())

    def alertas_para(self, especie: str, contenedor: Contenedor) -> list[str]:
        """Qué diría el motor lógico si se agrega ``especie`` a ``contenedor``."""
        base = self._base_actual()
        nombre = self.catalogo[especie].nombre
        alertas = [
            f"{nombre} no se lleva bien con {self.catalogo[r['Y']].nombre}, "
            f"que ya está en «{contenedor.nombre}»."
            for r in base.consultar("rival_en", contenedor.id, especie, Var("Y"))
        ]
        if not base.existe("tolera", especie, contenedor.luz):
            alertas.append(f"{nombre} no tolera luz «{contenedor.luz}».")
        return alertas

    def analizar(self, contenedor_id: int) -> dict:
        contenedor = self.contenedor(contenedor_id)
        base = self._base_actual()
        X, Y, Z = Var("X"), Var("Y"), Var("Z")
        return {
            "contenedor": contenedor,
            "especies": sorted({r["X"] for r in base.consultar("en", contenedor.id, X)}),
            "beneficios": _pares_unicos(base.consultar("beneficio", contenedor.id, X, Y), "X", "Y"),
            "problemas": _pares_unicos(base.consultar("problema", contenedor.id, X, Y), "X", "Y"),
            "luz_inadecuada": [r["X"] for r in base.consultar("luz_inadecuada", contenedor.id, X)],
            "recomendadas": sorted(r["Z"] for r in base.consultar("recomendada", contenedor.id, Z)),
        }

    def comparar(self, a: str, b: str) -> dict:
        if a not in self.catalogo or b not in self.catalogo:
            raise ErrorValidacion("Elige dos especies del catálogo.")
        if a == b:
            raise ErrorValidacion("Elige dos especies distintas.")
        if self.base.existe("conflicto", a, b):
            veredicto = "conflicto"
        elif self.base.existe("compatible", a, b):
            veredicto = "compatible"
        else:
            veredicto = "neutral"
        return {"a": a, "b": b, "veredicto": veredicto,
                "misma_familia": self.base.existe("misma_familia", a, b)}

    def companeras_de(self, especie: str) -> dict[str, list[str]]:
        Y = Var("Y")
        return {
            "amigas": sorted(r["Y"] for r in self.base.consultar("compatible", especie, Y)),
            "evitar": sorted(r["Y"] for r in self.base.consultar("conflicto", especie, Y)),
        }

    # --- Calendario y panel -----------------------------------------------
    def calendario(self, dias: int = 14) -> dict:
        if not 1 <= dias <= 60:
            raise ErrorValidacion("El periodo debe estar entre 1 y 60 días.")
        hoy = self.hoy()
        tareas = cal.tareas_del_periodo(self.siembras(), hoy, dias)
        return {"desde": hoy, "dias": dias, "agenda": cal.agrupar_por_fecha(tareas),
                "litros": cal.litros_totales(tareas)}

    def panel(self) -> dict:
        hoy = self.hoy()
        siembras = self.siembras()
        tareas_hoy = cal.tareas_del_periodo(siembras, hoy, 1)
        problemas = sum(len(self.analizar(c.id)["problemas"]) for c in self.contenedores())
        return {
            "hoy": hoy,
            "total_plantas": sum(s.cultivo.cantidad for s in siembras),
            "total_cultivos": len(siembras),
            "total_contenedores": len(self.contenedores()),
            "tareas_hoy": tareas_hoy,
            "litros_hoy": cal.litros_totales(tareas_hoy),
            "proximas": [(s, cal.dias_restantes(s, hoy), cal.progreso(s, hoy))
                         for s in cal.proximas_cosechas(siembras, hoy)],
            "listas": [s for s in siembras if cal.dias_restantes(s, hoy) < 0],
            "problemas": problemas,
        }
