"""Estadísticas del diario de observaciones (funciones puras)."""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from functools import reduce
from itertools import groupby
from operator import attrgetter

from modelos.observacion import Observacion


def filtrar(observaciones: Iterable[Observacion], especie: str = "", tipo: str = "") -> list[Observacion]:
    return [o for o in observaciones
            if (not especie or o.especie == especie) and (not tipo or o.tipo == tipo)]


def conteo_por_tipo(observaciones: Iterable[Observacion]) -> Counter:
    return Counter(map(attrgetter("tipo"), observaciones))


def cosecha_por_especie(observaciones: Iterable[Observacion]) -> list[tuple[str, int]]:
    """[(especie, gramos)] ordenado de mayor a menor."""
    cosechas = filter(lambda o: o.tipo == "cosecha", observaciones)
    totales = reduce(lambda acc, o: {**acc, o.especie: acc.get(o.especie, 0) + o.gramos}, cosechas, {})
    return sorted(totales.items(), key=lambda par: (-par[1], par[0]))


def gramos_totales(observaciones: Iterable[Observacion]) -> int:
    return sum(o.gramos for o in observaciones if o.tipo == "cosecha")


def por_mes(observaciones: Iterable[Observacion]) -> list[tuple[tuple[int, int], list[Observacion]]]:
    """Agrupa por (año, mes), del más reciente al más antiguo."""
    ordenadas = sorted(observaciones, key=lambda o: (o.fecha, o.id or 0), reverse=True)
    return [(mes, list(grupo)) for mes, grupo in groupby(ordenadas, key=lambda o: (o.fecha.year, o.fecha.month))]
