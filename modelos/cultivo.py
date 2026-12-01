"""Un cultivo es una siembra concreta: qué especie, dónde, cuándo y cuántas."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Cultivo:
    id: int | None
    especie: str
    contenedor_id: int
    fecha_siembra: date
    cantidad: int
    notas: str = ""
