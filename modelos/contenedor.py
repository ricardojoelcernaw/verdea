"""Contenedores donde se siembra: macetas, jardineras y bancales."""
from __future__ import annotations

from dataclasses import dataclass

from modelos.especie import NIVELES_LUZ


@dataclass
class Contenedor:
    """Clase base. ``factor_secado`` < 1 significa que el sustrato se seca antes."""

    id: int | None
    nombre: str
    luz: str
    capacidad: int

    tipo = "contenedor"
    etiqueta = "Contenedor"
    factor_secado = 1.0

    def __post_init__(self) -> None:
        self.nombre = (self.nombre or "").strip()
        if not 2 <= len(self.nombre) <= 40:
            raise ValueError("El nombre debe tener entre 2 y 40 caracteres.")
        if self.luz not in NIVELES_LUZ:
            raise ValueError("Elige un nivel de luz válido.")
        if not 1 <= int(self.capacidad) <= 60:
            raise ValueError("La capacidad debe estar entre 1 y 60 plantas.")
        self.capacidad = int(self.capacidad)

    def espacio_libre(self, plantas_ocupadas: int) -> int:
        return max(0, self.capacidad - plantas_ocupadas)


@dataclass
class Maceta(Contenedor):
    tipo = "maceta"
    etiqueta = "Maceta"
    factor_secado = 0.75


@dataclass
class Jardinera(Contenedor):
    tipo = "jardinera"
    etiqueta = "Jardinera colgante"
    factor_secado = 0.85


@dataclass
class Bancal(Contenedor):
    tipo = "bancal"
    etiqueta = "Bancal (cama elevada)"
    factor_secado = 1.0


TIPOS_CONTENEDOR: dict[str, type[Contenedor]] = {
    clase.tipo: clase for clase in (Maceta, Jardinera, Bancal)
}


def crear_contenedor(tipo: str, **datos) -> Contenedor:
    """Fábrica: instancia la subclase adecuada según el tipo."""
    try:
        clase = TIPOS_CONTENEDOR[tipo]
    except KeyError:
        raise ValueError("Tipo de contenedor desconocido.") from None
    return clase(**datos)
