"""Especies cultivables. Jerarquía de clases con herencia y polimorfismo."""
from __future__ import annotations

from dataclasses import dataclass

NIVELES_LUZ = ("pleno", "parcial", "sombra")


@dataclass(frozen=True)
class Especie:
    """Clase base: datos comunes de cualquier planta del catálogo."""

    clave: str
    nombre: str
    familia: str
    dias_cosecha: int
    riego_base_dias: float
    luz: tuple[str, ...]
    espacio_cm: int

    tipo = "Especie"
    tono = "base"          # clase CSS para la tarjeta
    icono = "🌱"
    factor_riego = 1.0      # multiplica los días entre riegos
    litros_base = 0.4       # litros por planta en cada riego

    def __post_init__(self) -> None:
        if self.dias_cosecha <= 0 or self.riego_base_dias <= 0:
            raise ValueError(f"Datos inválidos para la especie {self.clave}")
        if not set(self.luz) <= set(NIVELES_LUZ):
            raise ValueError(f"Nivel de luz desconocido en {self.clave}")

    def litros_por_planta(self) -> float:
        return round(self.litros_base * self.espacio_cm / 30, 2)

    def consejo(self) -> str:
        return "Mantén el sustrato húmedo pero sin encharcar."


@dataclass(frozen=True)
class Hortaliza(Especie):
    tipo = "Hortaliza"
    tono = "hortaliza"
    icono = "🥬"

    def consejo(self) -> str:
        return "Riega temprano por la mañana y abona cada 3 semanas."


@dataclass(frozen=True)
class Aromatica(Especie):
    tipo = "Aromática"
    tono = "aromatica"
    icono = "🌿"
    factor_riego = 1.3      # toleran mejor la sequía
    litros_base = 0.25

    def consejo(self) -> str:
        return "Poda las puntas para que ramifique; evita el exceso de agua."


@dataclass(frozen=True)
class DeFruto(Especie):
    tipo = "De fruto"
    tono = "fruto"
    icono = "🍅"
    factor_riego = 0.9      # piden agua más seguido al fructificar
    litros_base = 0.6

    def consejo(self) -> str:
        return "Coloca un tutor y riega en la base, sin mojar las hojas."
