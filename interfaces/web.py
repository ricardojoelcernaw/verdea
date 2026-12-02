"""Rutas web (Flask). Solo traducen peticiones HTTP a llamadas del GestorHuerto."""
from __future__ import annotations

from datetime import date

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, url_for

from modelos.contenedor import TIPOS_CONTENEDOR
from modelos.especie import NIVELES_LUZ
from modelos.observacion import TIPOS_OBSERVACION
from servicios.catalogo import especies_ordenadas
from servicios.explorador import ORDENES
from servicios.fichas import MESES, RASGOS, etiqueta_rasgo, meses_texto
from servicios.huerto import ErrorValidacion, GestorHuerto
from servicios.plagas import SINTOMAS, TIPOS_PLAGA, plagas_ordenadas

web = Blueprint("web", __name__)

DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
MESES_LARGOS = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
                "agosto", "septiembre", "octubre", "noviembre", "diciembre")
TIPOS_ESPECIE = ("Hortaliza", "Aromática", "De fruto")


def gestor() -> GestorHuerto:
    return current_app.extensions["verdea"]


@web.app_template_filter("fecha")
def fecha_es(valor: date) -> str:
    return f"{DIAS[valor.weekday()]} {valor.day} {MESES[valor.month - 1]}"


@web.app_template_filter("mes")
def mes_es(anio_mes: tuple[int, int]) -> str:
    anio, mes = anio_mes
    return f"{MESES_LARGOS[mes - 1]} {anio}"


@web.app_context_processor
def contexto_global() -> dict:
    g = gestor()
    return {"catalogo": g.catalogo, "fichas": g.fichas, "plagas": g.plagas, "especies": especies_ordenadas(),
            "tipos_contenedor": TIPOS_CONTENEDOR, "niveles_luz": NIVELES_LUZ, "rasgos": RASGOS,
            "sintomas": SINTOMAS, "tipos_plaga": TIPOS_PLAGA, "tipos_observacion": TIPOS_OBSERVACION,
            "etiqueta_rasgo": etiqueta_rasgo, "meses_texto": meses_texto, "mes_actual": MESES_LARGOS}


# --- Portada ---------------------------------------------------------------

@web.get("/")
def inicio():
    return render_template("inicio.html", i=gestor().inicio())


# --- Identificar y explorar --------------------------------------------------

@web.get("/identificar")
def identificar():
    respuestas = {a: request.args.get(a, "") for a in RASGOS}
    resultados = None
    if any(respuestas.values()):
        try:
            resultados = gestor().identificar(respuestas)
        except ErrorValidacion as error:
            flash(str(error), "error")
    elegidos = {a: v for a, v in respuestas.items() if v}
    return render_template("identificar.html", respuestas=respuestas, elegidos=elegidos, resultados=resultados)


@web.get("/especies")
def especies():
    a = request.args
    filtros = {"texto": a.get("q", "").strip()[:60], "tipo": a.get("tipo", ""), "luz": a.get("luz", ""),
               "familia": a.get("familia", ""), "orden": a.get("orden", "nombre")}
    lista = gestor().explorar(**filtros)
    return render_template("especies.html", lista=lista, f=filtros, ordenes=ORDENES,
                           tipos_especie=TIPOS_ESPECIE, familias=gestor().familias())


@web.get("/especies/<clave>")
def especie(clave: str):
    try:
        datos = gestor().ficha(clave)
    except ErrorValidacion:
        abort(404)
    return render_template("especie.html", d=datos)


@web.get("/familias")
def familias():
    return render_template("familias.html", familias=gestor().familias())


# --- Plagas y enfermedades ---------------------------------------------------

@web.get("/plagas")
def plagas():
    elegidos = [s for s in request.args.getlist("s") if s]
    especie_sel = request.args.get("especie", "")
    resultados = None
    if elegidos:
        try:
            resultados = gestor().diagnosticar(elegidos, especie_sel)
        except ErrorValidacion as error:
            flash(str(error), "error")
    tipo = request.args.get("tipo", "")
    lista = [p for p in plagas_ordenadas() if not tipo or p.tipo == tipo]
    return render_template("plagas.html", lista=lista, tipo=tipo, elegidos=elegidos,
                           especie_sel=especie_sel, resultados=resultados)


@web.get("/plagas/<clave>")
def plaga(clave: str):
    try:
        datos = gestor().ficha_plaga(clave)
    except ErrorValidacion:
        abort(404)
    return render_template("plaga.html", d=datos)


# --- Mi huerto ---------------------------------------------------------------

@web.get("/huerto")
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
    form = request.form if request.method == "POST" else request.args
    if request.method == "POST":
        try:
            cultivo, alertas = g.sembrar(form.get("especie", ""), form.get("contenedor"), form.get("fecha", ""),
                                         form.get("cantidad"), form.get("notas", ""))
            flash(f"Siembra registrada: {g.catalogo[cultivo.especie].nombre} × {cultivo.cantidad}.", "ok")
            for alerta in alertas:
                flash(alerta, "alerta")
            return redirect(url_for("web.cultivos"))
        except ErrorValidacion as error:
            flash(str(error), "error")
    return render_template("cultivos.html", siembras=g.siembras(), contenedores=g.contenedores(),
                           ocupacion=g.ocupacion(), hoy=g.hoy(), form=form)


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


@web.route("/diario", methods=["GET", "POST"])
def diario():
    g = gestor()
    if request.method == "POST":
        f = request.form
        try:
            obs = g.registrar_observacion(f.get("fecha", ""), f.get("especie", ""), f.get("tipo", ""),
                                          f.get("nota", ""), f.get("gramos"), f.get("plaga", ""),
                                          f.get("contenedor"))
            flash(f"Observación guardada: {obs.etiqueta.lower()} de {g.catalogo[obs.especie].nombre}.", "ok")
            return redirect(url_for("web.diario"))
        except ErrorValidacion as error:
            flash(str(error), "error")
    especie_f, tipo_f = request.args.get("especie", ""), request.args.get("tipo", "")
    return render_template("diario.html", d=g.diario(especie_f, tipo_f), especie_f=especie_f, tipo_f=tipo_f,
                           contenedores=g.contenedores(), hoy=g.hoy(), form=request.form,
                           nombres_contenedor={c.id: c.nombre for c in g.contenedores()})


@web.post("/diario/<int:observacion_id>/eliminar")
def eliminar_observacion(observacion_id: int):
    try:
        gestor().eliminar_observacion(observacion_id)
        flash("Observación eliminada.", "ok")
    except ErrorValidacion as error:
        flash(str(error), "error")
    return redirect(url_for("web.diario"))


@web.get("/conocimiento")
def conocimiento():
    g = gestor()
    especie_sel = request.args.get("especie") or "tomate"
    if especie_sel not in g.catalogo:
        especie_sel = "tomate"
    return render_template("conocimiento.html", reglas=g.base.reglas(), total_hechos=g.base.total_hechos(),
                           especie=especie_sel, relaciones=g.companeras_de(especie_sel))


@web.get("/acerca")
def acerca():
    return render_template("acerca.html")


# --- API JSON ----------------------------------------------------------------

def _especie_json(clave: str) -> dict:
    g = gestor()
    e, f = g.catalogo[clave], g.fichas[clave]
    return {"clave": clave, "nombre": e.nombre, "cientifico": f.cientifico, "familia": e.familia,
            "tipo": e.tipo, "dias_cosecha": e.dias_cosecha, "luz": list(e.luz), "espacio_cm": e.espacio_cm,
            "rasgos": f.rasgos, "meses_siembra": list(f.meses)}


@web.get("/api/especies")
def api_especies():
    lista = gestor().explorar(request.args.get("q", ""))
    return jsonify([_especie_json(e.clave) for e in lista])


@web.get("/api/especies/<clave>")
def api_especie(clave: str):
    if clave not in gestor().catalogo:
        return jsonify(error="Especie no encontrada"), 404
    return jsonify(_especie_json(clave))


@web.get("/api/identificar")
def api_identificar():
    try:
        resultados = gestor().identificar({a: request.args.get(a, "") for a in RASGOS})
    except ErrorValidacion as error:
        return jsonify(error=str(error)), 400
    return jsonify([r._asdict() for r in resultados])


@web.get("/salud")
def salud():
    return jsonify(estado="ok")


@web.app_errorhandler(404)
def no_encontrado(_error):
    return render_template("404.html"), 404
