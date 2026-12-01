"""Cálculo de riegos y cosechas con estilo funcional.

Todas las funciones son puras: reciben datos, devuelven datos nuevos y no
modifican nada externo. Se usan funciones de orden superior (map, filter,
sorted con key, reduce), generadores, comprensiones y tuplas inmutables.
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import reduce
from itertools import groupby
from typing import Iterator, NamedTuple

from modelos.contenedor import Contenedor
from modelos.cultivo import Cultivo
from modelos.especie import Especie

# Clima de la costa peruana: en verano el sustrato se seca más rápido.
FACTOR_ESTACION: dict[int, float] = {
    1: 0.7, 2: 0.7, 3: 0.8, 4: 1.0, 5: 1.1, 6: 1.4,
    7: 1.5, 8: 1.5, 9: 1.3, 10: 1.1, 11: 0.9, 12: 0.75,
}


class Siembra(NamedTuple):
    """Cultivo enriquecido con su especie y contenedor (tupla inmutable)."""

    cultivo: Cultivo
    especie: Especie
    contenedor: Contenedor


class Tarea(NamedTuple):
    fecha: date
    tipo: str          # "riego" | "cosecha"
    siembra: Siembra
    litros: float


def intervalo_riego(especie: Especie, contenedor: Contenedor, mes: int) -> int:
    """Días entre riegos según especie, contenedor y estación."""
    dias = (especie.riego_base_dias * especie.factor_riego
            * contenedor.factor_secado * FACTOR_ESTACION[mes])
    return max(1, round(dias))


def fecha_cosecha(siembra: Siembra) -> date:
    return siembra.cultivo.fecha_siembra + timedelta(days=siembra.especie.dias_cosecha)


def progreso(siembra: Siembra, hoy: date) -> float:
    """Fracción del ciclo completada, acotada a [0, 1]."""
    transcurridos = (hoy - siembra.cultivo.fecha_siembra).days
    return min(1.0, max(0.0, transcurridos / siembra.especie.dias_cosecha))


def dias_restantes(siembra: Siembra, hoy: date) -> int:
    return (fecha_cosecha(siembra) - hoy).days


def litros_por_riego(siembra: Siembra) -> float:
    return round(siembra.especie.litros_por_planta() * siembra.cultivo.cantidad, 2)


def fechas_de_riego(siembra: Siembra, desde: date, dias: int) -> Iterator[date]:
    """Generador: fechas de riego dentro de la ventana [desde, desde + dias)."""
    paso = intervalo_riego(siembra.especie, siembra.contenedor, desde.month)
    inicio = siembra.cultivo.fecha_siembra
    fin = min(desde + timedelta(days=dias), fecha_cosecha(siembra) + timedelta(days=1))
    # primer múltiplo del intervalo que cae en o después de "desde"
    saltos = max(0, -(-(desde - inicio).days // paso))
    actual = inicio + timedelta(days=saltos * paso)
    while actual < fin:
        yield actual
        actual += timedelta(days=paso)


def tareas_del_periodo(siembras: list[Siembra], desde: date, dias: int) -> list[Tarea]:
    """Lista ordenada de riegos y cosechas de todas las siembras."""
    riegos = (
        Tarea(f, "riego", s, litros_por_riego(s))
        for s in siembras
        for f in fechas_de_riego(s, desde, dias)
    )
    en_ventana = lambda t: desde <= t.fecha < desde + timedelta(days=dias)
    cosechas = filter(en_ventana, map(lambda s: Tarea(fecha_cosecha(s), "cosecha", s, 0.0), siembras))
    return sorted([*riegos, *cosechas], key=lambda t: (t.fecha, t.tipo != "cosecha", t.siembra.especie.nombre))


def agrupar_por_fecha(tareas: list[Tarea]) -> list[tuple[date, list[Tarea]]]:
    """Agrupa tareas (ya ordenadas por fecha) en pares (fecha, tareas)."""
    return [(fecha, list(grupo)) for fecha, grupo in groupby(tareas, key=lambda t: t.fecha)]


def litros_totales(tareas: list[Tarea]) -> float:
    return round(reduce(lambda total, t: total + t.litros, tareas, 0.0), 2)


def proximas_cosechas(siembras: list[Siembra], hoy: date, limite: int = 5) -> list[Siembra]:
    pendientes = filter(lambda s: dias_restantes(s, hoy) >= 0, siembras)
    return sorted(pendientes, key=fecha_cosecha)[:limite]
