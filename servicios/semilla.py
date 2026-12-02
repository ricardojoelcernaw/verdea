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


# (días atrás, especie, tipo, nota, gramos, plaga, índice del contenedor en DEMO)
DIARIO_DEMO: tuple = (
    (34, "rabanito", "crecimiento", "Germinaron casi todas las semillas en cuatro días.", 0, "", 1),
    (21, "tomate", "floracion", "Primeras flores amarillas en el racimo de abajo. Puse el tutor.", 0, "", 0),
    (15, "hierbabuena", "nota", "Las raíces ya llegan al borde de la maceta; habrá que separarla del perejil.", 0, "", 2),
    (9, "lechuga", "plaga", "Colonia de pulgones verdes en el cogollo de una lechuga. Lavé con jabón potásico.", 0, "pulgon", 1),
    (6, "lechuga", "cosecha", "Primera cosecha hoja por hoja para la ensalada del almuerzo.", 180, "", 1),
    (3, "albahaca", "cosecha", "Corté las puntas florales y salió para un pesto.", 60, "", 0),
    (1, "tomate", "crecimiento", "Ya hay seis frutos verdes del tamaño de una canica.", 0, "", 0),
)


def cargar_demo(gestor: GestorHuerto) -> bool:
    if not gestor.repo.esta_vacio():
        return False
    hoy = gestor.hoy()
    creados = []
    for nombre, tipo, luz, capacidad, cultivos in DEMO:
        contenedor = gestor.crear_contenedor(nombre, tipo, luz, capacidad)
        creados.append(contenedor)
        for especie, hace_dias, cantidad in cultivos:
            fecha = (hoy - timedelta(days=hace_dias)).isoformat()
            gestor.sembrar(especie, contenedor.id, fecha, cantidad)
    for hace_dias, especie, tipo, nota, gramos, plaga, indice in DIARIO_DEMO:
        fecha = (hoy - timedelta(days=hace_dias)).isoformat()
        gestor.registrar_observacion(fecha, especie, tipo, nota, gramos, plaga, creados[indice].id)
    return True
