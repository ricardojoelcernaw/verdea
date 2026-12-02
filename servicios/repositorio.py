"""Persistencia en SQLite (módulo estándar sqlite3)."""
from __future__ import annotations

import sqlite3
import threading
from datetime import date
from pathlib import Path

from modelos.contenedor import Contenedor, crear_contenedor
from modelos.cultivo import Cultivo
from modelos.observacion import Observacion

ESQUEMA = """
CREATE TABLE IF NOT EXISTS contenedores (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre    TEXT    NOT NULL,
    tipo      TEXT    NOT NULL,
    luz       TEXT    NOT NULL,
    capacidad INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS cultivos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    especie        TEXT    NOT NULL,
    contenedor_id  INTEGER NOT NULL REFERENCES contenedores(id) ON DELETE CASCADE,
    fecha_siembra  TEXT    NOT NULL,
    cantidad       INTEGER NOT NULL,
    notas          TEXT    NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS observaciones (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha          TEXT    NOT NULL,
    especie        TEXT    NOT NULL,
    tipo           TEXT    NOT NULL,
    nota           TEXT    NOT NULL,
    gramos         INTEGER NOT NULL DEFAULT 0,
    plaga          TEXT,
    contenedor_id  INTEGER REFERENCES contenedores(id) ON DELETE SET NULL
);
"""


class Repositorio:
    def __init__(self, ruta: str | Path) -> None:
        if str(ruta) != ":memory:":
            Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(str(ruta), check_same_thread=False)
        self._con.row_factory = sqlite3.Row
        self._con.execute("PRAGMA foreign_keys = ON")
        self._con.executescript(ESQUEMA)
        self._lock = threading.Lock()

    def _ejecutar(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        with self._lock, self._con:
            return self._con.execute(sql, params)

    def _filas(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self._con.execute(sql, params).fetchall()

    # --- Contenedores ----------------------------------------------------
    def listar_contenedores(self) -> list[Contenedor]:
        return [
            crear_contenedor(f["tipo"], id=f["id"], nombre=f["nombre"],
                             luz=f["luz"], capacidad=f["capacidad"])
            for f in self._filas("SELECT * FROM contenedores ORDER BY nombre")
        ]

    def guardar_contenedor(self, c: Contenedor) -> int:
        cur = self._ejecutar(
            "INSERT INTO contenedores (nombre, tipo, luz, capacidad) VALUES (?, ?, ?, ?)",
            (c.nombre, c.tipo, c.luz, c.capacidad),
        )
        return cur.lastrowid

    def eliminar_contenedor(self, contenedor_id: int) -> bool:
        return self._ejecutar("DELETE FROM contenedores WHERE id = ?", (contenedor_id,)).rowcount > 0

    # --- Cultivos --------------------------------------------------------
    def listar_cultivos(self) -> list[Cultivo]:
        return [
            Cultivo(f["id"], f["especie"], f["contenedor_id"],
                    date.fromisoformat(f["fecha_siembra"]), f["cantidad"], f["notas"])
            for f in self._filas("SELECT * FROM cultivos ORDER BY fecha_siembra")
        ]

    def guardar_cultivo(self, c: Cultivo) -> int:
        cur = self._ejecutar(
            "INSERT INTO cultivos (especie, contenedor_id, fecha_siembra, cantidad, notas)"
            " VALUES (?, ?, ?, ?, ?)",
            (c.especie, c.contenedor_id, c.fecha_siembra.isoformat(), c.cantidad, c.notas),
        )
        return cur.lastrowid

    def eliminar_cultivo(self, cultivo_id: int) -> bool:
        return self._ejecutar("DELETE FROM cultivos WHERE id = ?", (cultivo_id,)).rowcount > 0

    # --- Observaciones (diario) -------------------------------------------
    def listar_observaciones(self) -> list[Observacion]:
        return [
            Observacion(f["id"], date.fromisoformat(f["fecha"]), f["especie"], f["tipo"], f["nota"],
                        f["gramos"], f["plaga"], f["contenedor_id"])
            for f in self._filas("SELECT * FROM observaciones ORDER BY fecha DESC, id DESC")
        ]

    def guardar_observacion(self, o: Observacion) -> int:
        cur = self._ejecutar(
            "INSERT INTO observaciones (fecha, especie, tipo, nota, gramos, plaga, contenedor_id)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (o.fecha.isoformat(), o.especie, o.tipo, o.nota, o.gramos, o.plaga, o.contenedor_id),
        )
        return cur.lastrowid

    def eliminar_observacion(self, observacion_id: int) -> bool:
        return self._ejecutar("DELETE FROM observaciones WHERE id = ?", (observacion_id,)).rowcount > 0

    def esta_vacio(self) -> bool:
        return not self._filas("SELECT 1 FROM contenedores LIMIT 1")
