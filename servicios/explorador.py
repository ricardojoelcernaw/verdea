"""Búsqueda, filtros y puntajes (paradigma funcional).

Todas las funciones son puras: reciben datos y devuelven datos nuevos, sin
modificar nada. Se apoyan en ``filter``, ``sorted`` con claves, ``reduce``,
``itertools.groupby`` y composición de predicados.
"""
from __future__ import annotations

import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable
from functools import reduce
from itertools import groupby
from typing import NamedTuple

from modelos.especie import Especie
from servicios.fichas import Ficha


class Resultado(NamedTuple):
    clave: str
    puntaje: int          # 0 a 100
    coincidencias: int


# --- Texto ---------------------------------------------------------------

def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes: «Ají» -> «aji»."""
    descompuesto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn").lower().strip()


# --- Explorar especies -----------------------------------------------------

ORDENES: dict[str, tuple[str, Callable[[Especie], object]]] = {
    "nombre": ("A › Z", lambda e: normalizar(e.nombre)),
    "rapida": ("Cosecha más rápida", lambda e: (e.dias_cosecha, e.nombre)),
    "riego": ("Menos riego", lambda e: (-e.riego_base_dias * e.factor_riego, e.nombre)),
    "espacio": ("Menos espacio", lambda e: (e.espacio_cm, e.nombre)),
}


def _todos(*predicados: Callable[[Especie], bool]) -> Callable[[Especie], bool]:
    """Compone varios predicados en uno solo (todos deben cumplirse)."""
    return lambda e: all(p(e) for p in predicados)


def buscar_especies(
    especies: Iterable[Especie],
    fichas: dict[str, Ficha],
    texto: str = "",
    tipo: str = "",
    luz: str = "",
    familia: str = "",
    orden: str = "nombre",
) -> list[Especie]:
    consulta = normalizar(texto)

    def coincide_texto(e: Especie) -> bool:
        ficha = fichas.get(e.clave)
        campos = (e.nombre, e.familia, e.tipo, ficha.cientifico if ficha else "")
        return not consulta or any(consulta in normalizar(c) for c in campos)

    filtro = _todos(
        coincide_texto,
        lambda e: not tipo or normalizar(e.tipo) == normalizar(tipo),
        lambda e: not luz or luz in e.luz,
        lambda e: not familia or e.familia == familia,
    )
    clave_orden = ORDENES.get(orden, ORDENES["nombre"])[1]
    return sorted(filter(filtro, especies), key=clave_orden)


def agrupar_por_familia(especies: Iterable[Especie]) -> list[tuple[str, list[Especie]]]:
    ordenadas = sorted(especies, key=lambda e: (e.familia, e.nombre))
    return [(familia, list(grupo)) for familia, grupo in groupby(ordenadas, key=lambda e: e.familia)]


def para_sembrar_en(fichas: dict[str, Ficha], mes: int) -> list[str]:
    return [clave for clave, ficha in fichas.items() if mes in ficha.meses]


def rasgos_comunes(a: Ficha, b: Ficha) -> int:
    return sum(1 for atributo, valor in a.rasgos.items() if b.rasgos.get(atributo) == valor)


def parecidas(clave: str, fichas: dict[str, Ficha], cuantas: int = 3) -> list[str]:
    """Especies con más rasgos en común (útil para no confundirlas)."""
    base = fichas[clave]
    otras = ((otra, rasgos_comunes(base, f)) for otra, f in fichas.items() if otra != clave)
    return [otra for otra, n in sorted(otras, key=lambda par: (-par[1], par[0]))[:cuantas] if n >= 2]


# --- Puntajes (identificación y diagnóstico) -------------------------------

def contar_coincidencias(conjuntos: Iterable[set[str]]) -> Counter:
    """Cuántas veces aparece cada candidato en los conjuntos de respuestas."""
    return reduce(lambda total, conjunto: total + Counter(conjunto), conjuntos, Counter())


def ranking(
    conteo: Counter,
    puntaje: Callable[[str, int], float],
    limite: int = 6,
) -> list[Resultado]:
    resultados = (Resultado(clave, round(puntaje(clave, n) * 100), n) for clave, n in conteo.items())
    return sorted(resultados, key=lambda r: (-r.puntaje, r.clave))[:limite]
