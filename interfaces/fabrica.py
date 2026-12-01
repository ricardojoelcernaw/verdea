"""Fábrica de la aplicación Flask (permite crear instancias aisladas para pruebas)."""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask

from interfaces.web import web
from servicios.huerto import GestorHuerto
from servicios.repositorio import Repositorio
from servicios.semilla import cargar_demo

RAIZ = Path(__file__).resolve().parent.parent


def create_app(ruta_bd: str | None = None, con_demo: bool = True) -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = os.environ.get("SECRET_KEY", "solo-para-desarrollo")

    ruta_bd = ruta_bd or os.environ.get("VERDEA_BD") or str(RAIZ / "datos" / "verdea.db")
    gestor = GestorHuerto(Repositorio(ruta_bd))
    if con_demo:
        cargar_demo(gestor)
    app.extensions["verdea"] = gestor
    app.register_blueprint(web)
    return app
