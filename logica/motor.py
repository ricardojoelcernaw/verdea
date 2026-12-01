"""Motor de inferencia lógica al estilo Prolog, escrito en Python puro.

Paradigma lógico: el programa no dice *cómo* encontrar una respuesta, sino
*qué* es verdad (hechos) y *cuándo* algo se deduce (reglas). El motor busca
las respuestas mediante:

- unificación de términos (emparejar patrones con variables),
- encadenamiento hacia atrás (backward chaining) con retroceso (backtracking),
- negación como fallo (``no``) y el predicado incorporado ``distinto``.

Ejemplo::

    base = BaseConocimiento()
    base.hecho("companera", "tomate", "albahaca")
    X, Y = Var("X"), Var("Y")
    base.regla(("compatible", X, Y), ("companera", X, Y))
    base.consultar("compatible", "tomate", Var("Q"))   # -> [{"Q": "albahaca"}]
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import count
from typing import Iterator

PREDICADOS_INCORPORADOS = ("no", "distinto")
PROFUNDIDAD_MAXIMA = 200


@dataclass(frozen=True)
class Var:
    """Variable lógica. Dos Var con el mismo nombre son la misma variable."""

    nombre: str

    def __repr__(self) -> str:
        return self.nombre


@dataclass(frozen=True)
class Regla:
    """Cláusula de Horn: ``cabeza :- cuerpo1, cuerpo2, ...``."""

    cabeza: tuple
    cuerpo: tuple = ()

    def __str__(self) -> str:
        cabeza = formatear(self.cabeza)
        if not self.cuerpo:
            return f"{cabeza}."
        return f"{cabeza} :- " + ", ".join(formatear(m) for m in self.cuerpo) + "."


def formatear(termino) -> str:
    """Convierte una meta en texto con sintaxis tipo Prolog."""
    if isinstance(termino, tuple):
        functor, *args = termino
        return f"{functor}(" + ", ".join(formatear(a) for a in args) + ")"
    return str(termino)


# --- Unificación (funciones puras: no modifican la sustitución recibida) ---

def resolver(termino, sustitucion: dict):
    """Sigue la cadena de enlaces de una variable hasta su valor final."""
    while isinstance(termino, Var) and termino in sustitucion:
        termino = sustitucion[termino]
    return termino


def sustituir(termino, sustitucion: dict):
    """Aplica la sustitución en profundidad (también dentro de tuplas)."""
    termino = resolver(termino, sustitucion)
    if isinstance(termino, tuple):
        return tuple(sustituir(t, sustitucion) for t in termino)
    return termino


def unificar(a, b, sustitucion: dict) -> dict | None:
    """Devuelve una sustitución nueva que hace iguales a ``a`` y ``b``, o None."""
    a, b = resolver(a, sustitucion), resolver(b, sustitucion)
    if a == b:
        return sustitucion
    if isinstance(a, Var):
        return {**sustitucion, a: b}
    if isinstance(b, Var):
        return {**sustitucion, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        for x, y in zip(a, b):
            sustitucion = unificar(x, y, sustitucion)
            if sustitucion is None:
                return None
        return sustitucion
    return None


def variables_de(termino) -> list[Var]:
    """Variables que aparecen en un término, en orden y sin repetir."""
    if isinstance(termino, Var):
        return [termino]
    if isinstance(termino, tuple):
        vistas: list[Var] = []
        for t in termino:
            vistas += [v for v in variables_de(t) if v not in vistas]
        return vistas
    return []


class BaseConocimiento:
    """Conjunto de hechos y reglas sobre el que se hacen consultas."""

    def __init__(self) -> None:
        self._hechos: dict[tuple, list[tuple]] = defaultdict(list)
        self._reglas: dict[tuple, list[Regla]] = defaultdict(list)
        self._contador = count()

    # --- Construcción ---------------------------------------------------
    def hecho(self, functor: str, *args) -> None:
        if any(isinstance(a, Var) for a in args):
            raise ValueError("Un hecho no puede contener variables")
        meta = (functor, *args)
        lista = self._hechos[(functor, len(args))]
        if meta not in lista:
            lista.append(meta)

    def regla(self, cabeza: tuple, *cuerpo: tuple) -> None:
        self._reglas[(cabeza[0], len(cabeza) - 1)].append(Regla(cabeza, tuple(cuerpo)))

    def retractar(self, functor: str) -> None:
        """Elimina todos los hechos de un predicado (para datos dinámicos)."""
        for clave in [k for k in self._hechos if k[0] == functor]:
            del self._hechos[clave]

    def clonar(self) -> "BaseConocimiento":
        copia = BaseConocimiento()
        copia._hechos = defaultdict(list, {k: list(v) for k, v in self._hechos.items()})
        copia._reglas = defaultdict(list, {k: list(v) for k, v in self._reglas.items()})
        return copia

    # --- Consulta -------------------------------------------------------
    def consultar(self, functor: str, *args) -> list[dict[str, object]]:
        """Todas las respuestas (sin duplicados) para las variables de la meta."""
        meta = (functor, *args)
        variables = variables_de(meta)
        respuestas: list[dict[str, object]] = []
        for s in self._demostrar((meta,), {}, 0):
            respuesta = {v.nombre: sustituir(v, s) for v in variables}
            if respuesta not in respuestas:
                respuestas.append(respuesta)
        return respuestas

    def existe(self, functor: str, *args) -> bool:
        return next(self._demostrar(((functor, *args),), {}, 0), None) is not None

    def _demostrar(self, metas: tuple, s: dict, profundidad: int) -> Iterator[dict]:
        if not metas:
            yield s
            return
        if profundidad > PROFUNDIDAD_MAXIMA:
            raise RecursionError("La consulta superó la profundidad máxima")

        meta, resto = metas[0], metas[1:]
        functor = meta[0]

        if functor == "no":  # negación como fallo
            if next(self._demostrar((meta[1],), s, profundidad + 1), None) is None:
                yield from self._demostrar(resto, s, profundidad + 1)
            return
        if functor == "distinto":
            if resolver(meta[1], s) != resolver(meta[2], s):
                yield from self._demostrar(resto, s, profundidad + 1)
            return

        clave = (functor, len(meta) - 1)
        for hecho in self._hechos.get(clave, ()):
            s2 = unificar(meta, hecho, s)
            if s2 is not None:
                yield from self._demostrar(resto, s2, profundidad + 1)
        for regla in self._reglas.get(clave, ()):
            cabeza, cuerpo = self._renombrar(regla)
            s2 = unificar(meta, cabeza, s)
            if s2 is not None:
                yield from self._demostrar(cuerpo + resto, s2, profundidad + 1)

    def _renombrar(self, regla: Regla) -> tuple[tuple, tuple]:
        """Variables frescas para cada uso de una regla (evita choques de nombres)."""
        n = next(self._contador)
        mapa = {v: Var(f"{v.nombre}_{n}") for v in variables_de((regla.cabeza, *regla.cuerpo))}
        return sustituir(regla.cabeza, mapa), tuple(sustituir(m, mapa) for m in regla.cuerpo)

    # --- Presentación ---------------------------------------------------
    def reglas(self) -> list[Regla]:
        return [r for lista in self._reglas.values() for r in lista]

    def total_hechos(self) -> int:
        return sum(len(v) for v in self._hechos.values())
