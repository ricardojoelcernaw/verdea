"""Base de conocimiento del huerto: hechos del catálogo + reglas de inferencia."""
from __future__ import annotations

from collections.abc import Iterable

from logica.motor import BaseConocimiento, Var
from modelos.contenedor import Contenedor
from modelos.cultivo import Cultivo
from modelos.especie import Especie

X, Y, Z, C, F, L = (Var(n) for n in "XYZCFL")


def construir_base(
    catalogo: dict[str, Especie],
    companeras: Iterable[tuple[str, str]],
    antagonistas: Iterable[tuple[str, str]],
) -> BaseConocimiento:
    """Crea la base estática (no depende del huerto del usuario)."""
    base = BaseConocimiento()

    # Hechos
    for especie in catalogo.values():
        base.hecho("especie", especie.clave)
        base.hecho("familia", especie.clave, especie.familia)
        for nivel in especie.luz:
            base.hecho("tolera", especie.clave, nivel)
    for a, b in companeras:
        base.hecho("companera", a, b)
    for a, b in antagonistas:
        base.hecho("antagonista", a, b)

    # Reglas (las relaciones son simétricas)
    base.regla(("compatible", X, Y), ("companera", X, Y))
    base.regla(("compatible", X, Y), ("companera", Y, X))
    base.regla(("conflicto", X, Y), ("antagonista", X, Y))
    base.regla(("conflicto", X, Y), ("antagonista", Y, X))
    base.regla(("misma_familia", X, Y),
               ("familia", X, F), ("familia", Y, F), ("distinto", X, Y))

    # Reglas sobre el huerto del usuario (usan los hechos dinámicos en/2 y luz/2)
    base.regla(("beneficio", C, X, Y),
               ("en", C, X), ("en", C, Y), ("distinto", X, Y), ("compatible", X, Y))
    base.regla(("problema", C, X, Y),
               ("en", C, X), ("en", C, Y), ("distinto", X, Y), ("conflicto", X, Y))
    base.regla(("luz_inadecuada", C, X),
               ("en", C, X), ("luz", C, L), ("no", ("tolera", X, L)))
    base.regla(("rival_en", C, Z, Y),
               ("en", C, Y), ("conflicto", Y, Z))
    base.regla(("choca_con_contenedor", C, Z), ("rival_en", C, Z, Y))
    base.regla(("recomendada", C, Z),
               ("en", C, X), ("compatible", X, Z), ("no", ("en", C, Z)),
               ("luz", C, L), ("tolera", Z, L),
               ("no", ("choca_con_contenedor", C, Z)))
    return base


def con_huerto(
    base: BaseConocimiento,
    contenedores: Iterable[Contenedor],
    cultivos: Iterable[Cultivo],
) -> BaseConocimiento:
    """Devuelve una copia de la base con los hechos del huerto actual."""
    copia = base.clonar()
    for contenedor in contenedores:
        copia.hecho("luz", contenedor.id, contenedor.luz)
    for cultivo in cultivos:
        copia.hecho("en", cultivo.contenedor_id, cultivo.especie)
    return copia
