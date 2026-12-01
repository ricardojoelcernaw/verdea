"""Datos de demostración: se cargan solo si la base de datos está vacía."""
from __future__ import annotations

from datetime import timedelta

from servicios.huerto import GestorHuerto

# (nombre, tipo, luz, capacidad, [(especie, días desde la siembra, cantidad)])
DEMO: tuple = (
    ("Balcón soleado", "bancal", "pleno", 12,
     [("tomate", 62, 2), ("albahaca", 30, 3), ("cebolla", 20, 4)]),
    ("Jardinera de la ventana", "jardinera", "parcial", 6,
     [("lechuga", 44, 3), ("rabanito", 25, 2)]),
    ("Maceta de la cocina", "maceta", "parcial", 3,
     [("hierbabuena", 40, 1), ("perejil", 12, 1)]),
)


def cargar_demo(gestor: GestorHuerto) -> bool:
    if not gestor.repo.esta_vacio():
        return False
    hoy = gestor.hoy()
    for nombre, tipo, luz, capacidad, cultivos in DEMO:
        contenedor = gestor.crear_contenedor(nombre, tipo, luz, capacidad)
        for especie, hace_dias, cantidad in cultivos:
            fecha = (hoy - timedelta(days=hace_dias)).isoformat()
            gestor.sembrar(especie, contenedor.id, fecha, cantidad)
    return True
