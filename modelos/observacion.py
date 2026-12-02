"""Observación del diario del huerto (lo que el usuario ve y anota)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

# tipo -> (etiqueta, icono)
TIPOS_OBSERVACION: dict[str, tuple[str, str]] = {
    "crecimiento": ("Crecimiento", "🌱"),
    "floracion": ("Floración", "🌼"),
    "cosecha": ("Cosecha", "🧺"),
    "plaga": ("Plaga o enfermedad", "🐛"),
    "nota": ("Nota", "📝"),
}


@dataclass(frozen=True)
class Observacion:
    id: int | None
    fecha: date
    especie: str
    tipo: str
    nota: str
    gramos: int = 0                 # solo para cosechas
    plaga: str | None = None        # solo para tipo "plaga"
    contenedor_id: int | None = None

    @property
    def etiqueta(self) -> str:
        return TIPOS_OBSERVACION[self.tipo][0]

    @property
    def icono(self) -> str:
        return TIPOS_OBSERVACION[self.tipo][1]
