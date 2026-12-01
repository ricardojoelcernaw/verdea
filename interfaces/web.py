"""Rutas web (Flask). Solo traducen peticiones HTTP a llamadas del GestorHuerto."""
from __future__ import annotations

from datetime import date

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for

from modelos.contenedor import TIPOS_CONTENEDOR
from modelos.especie import NIVELES_LUZ
from servicios.catalogo import especies_ordenadas
from servicios.huerto import ErrorValidacion, GestorHuerto

web = Blueprint("web", __name__)

DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic")


def gestor() -> GestorHuerto:
    return current_app.extensions["verdea"]


@web.app_template_filter("fecha")
def fecha_es(valor: date) -> str:
    return f"{DIAS[valor.weekday()]} {valor.day} {MESES[valor.month - 1]}"


@web.app_context_processor
def contexto_global() -> dict:
    g = gestor()
    return {"catalogo": g.catalogo, "especies": especies_ordenadas(),
            "tipos_contenedor": TIPOS_CONTENEDOR, "niveles_luz": NIVELES_LUZ}


@web.get("/")
def panel():
    return render_template("panel.html", p=gestor().panel())


@web.route("/contenedores", methods=["GET", "POST"])
def contenedores():
    g = gestor()
    if request.method == "POST":
        f = request.form
        try:
            nuevo = g.crear_contenedor(f.get("nombre", ""), f.get("tipo", ""), f.get("luz", ""), f.get("capacidad"))
            flash(f"Contenedor «{nuevo.nombre}» creado.", "ok")
            return redirect(url_for("web.contenedores"))
        except ErrorValidacion as error:
            flash(str(error), "error")
    return render_template("contenedores.html", contenedores=g.contenedores(),
                           ocupacion=g.ocupacion(), form=request.form)


@web.post("/contenedores/<int:contenedor_id>/eliminar")
def eliminar_contenedor(contenedor_id: int):
    try:
        gestor().eliminar_contenedor(contenedor_id)
        flash("Contenedor eliminado junto con sus cultivos.", "ok")
    except ErrorValidacion as error:
        flash(str(error), "error")
    return redirect(url_for("web.contenedores"))


@web.route("/cultivos", methods=["GET", "POST"])
def cultivos():
    g = gestor()
    if request.method == "POST":
        f = request.form
        try:
            cultivo, alertas = g.sembrar(f.get("especie", ""), f.get("contenedor"), f.get("fecha", ""),
                                         f.get("cantidad"), f.get("notas", ""))
            flash(f"Siembra registrada: {g.catalogo[cultivo.especie].nombre} × {cultivo.cantidad}.", "ok")
            for alerta in alertas:
                flash(alerta, "alerta")
            return redirect(url_for("web.cultivos"))
        except ErrorValidacion as error:
            flash(str(error), "error")
    return render_template("cultivos.html", siembras=g.siembras(), contenedores=g.contenedores(),
                           ocupacion=g.ocupacion(), hoy=g.hoy(), form=request.form)


@web.post("/cultivos/<int:cultivo_id>/eliminar")
def eliminar_cultivo(cultivo_id: int):
    try:
        gestor().eliminar_cultivo(cultivo_id)
        flash("Cultivo eliminado.", "ok")
    except ErrorValidacion as error:
        flash(str(error), "error")
    return redirect(url_for("web.cultivos"))


@web.get("/compatibilidad")
def compatibilidad():
    g = gestor()
    contenedores = g.contenedores()
    analisis = comparacion = None
    seleccionado = request.args.get("contenedor", type=int)
    if seleccionado is None and contenedores:
        seleccionado = contenedores[0].id
    try:
        if seleccionado is not None:
            analisis = g.analizar(seleccionado)
        a, b = request.args.get("a"), request.args.get("b")
        if a and b:
            comparacion = g.comparar(a, b)
    except ErrorValidacion as error:
        flash(str(error), "error")
    return render_template("compatibilidad.html", contenedores=contenedores, seleccionado=seleccionado,
                           analisis=analisis, comparacion=comparacion, args=request.args)


@web.get("/calendario")
def calendario():
    dias = request.args.get("dias", default=14, type=int)
    try:
        datos = gestor().calendario(dias)
    except ErrorValidacion as error:
        flash(str(error), "error")
        datos = gestor().calendario(14)
    return render_template("calendario.html", c=datos)


@web.get("/conocimiento")
def conocimiento():
    g = gestor()
    especie = request.args.get("especie") or "tomate"
    if especie not in g.catalogo:
        especie = "tomate"
    return render_template("conocimiento.html", reglas=g.base.reglas(), total_hechos=g.base.total_hechos(),
                           especie=especie, relaciones=g.companeras_de(especie))


@web.get("/salud")
def salud():
    return jsonify(estado="ok")
