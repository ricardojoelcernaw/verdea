"""Catálogo de especies y relaciones de asociación de cultivos.

Los datos se guardan como tuplas (inmutables) y se transforman en un
diccionario ``clave -> Especie`` con una comprensión de diccionario.
"""
from __future__ import annotations

from modelos.especie import Aromatica, DeFruto, Especie, Hortaliza

P, M, S = "pleno", "parcial", "sombra"

# (clase, clave, nombre, familia, días a cosecha, días entre riegos, luz, espacio cm)
_DATOS: tuple[tuple, ...] = (
    (DeFruto,   "tomate",     "Tomate cherry", "solanáceas",     75, 2, (P,),       45),
    (DeFruto,   "aji",        "Ají amarillo",  "solanáceas",     110, 2, (P,),      40),
    (Hortaliza, "papa",       "Papa nativa",   "solanáceas",     120, 4, (P,),      35),
    (DeFruto,   "pepino",     "Pepino",        "cucurbitáceas",  60, 2, (P,),       40),
    (DeFruto,   "fresa",      "Fresa",         "rosáceas",       90, 2, (P, M),     25),
    (Hortaliza, "lechuga",    "Lechuga",       "asteráceas",     50, 2, (P, M, S),  25),
    (Hortaliza, "espinaca",   "Espinaca",      "amarantáceas",   45, 2, (M, S),     20),
    (Hortaliza, "zanahoria",  "Zanahoria",     "apiáceas",       80, 3, (P, M),     8),
    (Hortaliza, "rabanito",   "Rabanito",      "brasicáceas",    28, 2, (P, M),     6),
    (Hortaliza, "cebolla",    "Cebolla china", "amarilidáceas",  70, 3, (P, M),     10),
    (Hortaliza, "ajo",        "Ajo",           "amarilidáceas",  150, 4, (P,),      10),
    (Hortaliza, "vainita",    "Vainita",       "fabáceas",       60, 3, (P,),       20),
    (Aromatica, "albahaca",   "Albahaca",      "lamiáceas",      40, 2, (P, M),     25),
    (Aromatica, "hierbabuena", "Hierbabuena",  "lamiáceas",      60, 2, (M, S),     30),
    (Aromatica, "perejil",    "Perejil",       "apiáceas",       70, 3, (P, M, S),  15),
    (Aromatica, "culantro",   "Culantro",      "apiáceas",       45, 2, (P, M),     12),
)

CATALOGO: dict[str, Especie] = {
    fila[1]: fila[0](*fila[1:]) for fila in _DATOS
}

# Asociaciones favorables (se benefician mutuamente).
COMPANERAS: tuple[tuple[str, str], ...] = (
    ("tomate", "albahaca"), ("tomate", "zanahoria"), ("tomate", "cebolla"),
    ("tomate", "perejil"), ("tomate", "ajo"), ("aji", "albahaca"),
    ("aji", "cebolla"), ("lechuga", "zanahoria"), ("lechuga", "rabanito"),
    ("lechuga", "fresa"), ("lechuga", "pepino"), ("lechuga", "cebolla"),
    ("zanahoria", "cebolla"), ("zanahoria", "rabanito"), ("vainita", "zanahoria"),
    ("vainita", "pepino"), ("vainita", "papa"), ("vainita", "lechuga"),
    ("fresa", "espinaca"), ("fresa", "ajo"), ("espinaca", "rabanito"),
    ("pepino", "culantro"), ("culantro", "espinaca"), ("papa", "culantro"),
)

# Asociaciones desfavorables (compiten o se perjudican).
ANTAGONISTAS: tuple[tuple[str, str], ...] = (
    ("tomate", "papa"), ("tomate", "pepino"), ("papa", "pepino"),
    ("vainita", "cebolla"), ("vainita", "ajo"), ("hierbabuena", "perejil"),
    ("hierbabuena", "albahaca"), ("zanahoria", "culantro"), ("aji", "vainita"),
)


def especies_ordenadas() -> list[Especie]:
    return sorted(CATALOGO.values(), key=lambda e: e.nombre)


def nombre_de(clave: str) -> str:
    especie = CATALOGO.get(clave)
    return especie.nombre if especie else clave
