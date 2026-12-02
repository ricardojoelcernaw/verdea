"""Servicio principal: une persistencia (POO), lógica y cálculos funcionales."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Callable
from zoneinfo import ZoneInfo

from logica.base_huerto import con_huerto, construir_base
from logica.motor import Var
from modelos.contenedor import Contenedor, crear_contenedor
from modelos.cultivo import Cultivo
from modelos.observacion import TIPOS_OBSERVACION, Observacion
from servicios import calendario as cal
from servicios import diario
from servicios import explorador as ex
from servicios.catalogo import ANTAGONISTAS, CATALOGO, COMPANERAS
from servicios.fichas import FICHAS, RASGOS
from servicios.plagas import PLAGAS, SINTOMAS
from servicios.repositorio import Repositorio


class ErrorValidacion(ValueError):
    """Error de datos ingresados por el usuario (se muestra en el formulario)."""


def hoy_en_lima() -> date:
    return datetime.now(ZoneInfo("America/Lima")).date()


def _pares_unicos(respuestas: list[dict], a: str, b: str) -> list[tuple[str, str]]:
    """(X, Y) y (Y, X) representan la misma relación: se deja una sola."""
    vistos = {frozenset((r[a], r[b])) for r in respuestas}
    return sorted(tuple(sorted(par)) for par in vistos)


class GestorHuerto:
    def __init__(self, repo: Repositorio, hoy: Callable[[], date] = hoy_en_lima) -> None:
        self.repo = repo
        self.hoy = hoy
        self.catalogo = CATALOGO
        self.fichas = FICHAS
        self.plagas = PLAGAS
        self.base = construir_base(CATALOGO, COMPANERAS, ANTAGONISTAS, FICHAS, PLAGAS)

    # --- Contenedores ----------------------------------------------------
    def contenedores(self) -> list[Contenedor]:
        return self.repo.listar_contenedores()

    def contenedor(self, contenedor_id: int) -> Contenedor:
        encontrado = next((c for c in self.contenedores() if c.id == contenedor_id), None)
        if encontrado is None:
            raise ErrorValidacion("El contenedor no existe.")
        return encontrado

    def crear_contenedor(self, nombre: str, tipo: str, luz: str, capacidad) -> Contenedor:
        try:
            capacidad = int(capacidad)
        except (TypeError, ValueError):
            raise ErrorValidacion("La capacidad debe ser un número entero.") from None
        try:
            nuevo = crear_contenedor(tipo, id=None, nombre=nombre, luz=luz, capacidad=capacidad)
        except ValueError as error:
            raise ErrorValidacion(str(error)) from error
        if any(c.nombre.lower() == nuevo.nombre.lower() for c in self.contenedores()):
            raise ErrorValidacion("Ya tienes un contenedor con ese nombre.")
        nuevo.id = self.repo.guardar_contenedor(nuevo)
        return nuevo

    def eliminar_contenedor(self, contenedor_id: int) -> None:
        if not self.repo.eliminar_contenedor(contenedor_id):
            raise ErrorValidacion("El contenedor no existe.")

    def ocupacion(self) -> Counter:
        """Plantas sembradas por contenedor: {contenedor_id: cantidad}."""
        ocupacion: Counter = Counter()
        for c in self.repo.listar_cultivos():
            ocupacion[c.contenedor_id] += c.cantidad
        return ocupacion

    # --- Cultivos --------------------------------------------------------
    def siembras(self) -> list[cal.Siembra]:
        por_id = {c.id: c for c in self.contenedores()}
        return [
            cal.Siembra(c, self.catalogo[c.especie], por_id[c.contenedor_id])
            for c in self.repo.listar_cultivos()
            if c.especie in self.catalogo and c.contenedor_id in por_id
        ]

    def sembrar(self, especie: str, contenedor_id, fecha: str, cantidad, notas: str = "") -> tuple[Cultivo, list[str]]:
        """Registra una siembra validando datos. Devuelve el cultivo y alertas lógicas."""
        if especie not in self.catalogo:
            raise ErrorValidacion("Elige una especie del catálogo.")
        try:
            contenedor_id = int(contenedor_id)
            cantidad = int(cantidad)
        except (TypeError, ValueError):
            raise ErrorValidacion("Contenedor y cantidad deben ser números.") from None
        contenedor = self.contenedor(contenedor_id)
        try:
            fecha_siembra = date.fromisoformat(fecha)
        except (TypeError, ValueError):
            raise ErrorValidacion("La fecha no es válida (usa AAAA-MM-DD).") from None
        hoy = self.hoy()
        if fecha_siembra > hoy + timedelta(days=60):
            raise ErrorValidacion("Solo puedes planificar siembras hasta 60 días adelante.")
        if fecha_siembra < hoy - timedelta(days=365):
            raise ErrorValidacion("La fecha de siembra es de hace más de un año.")
        libre = contenedor.espacio_libre(self.ocupacion()[contenedor_id])
        if not 1 <= cantidad <= libre:
            raise ErrorValidacion(f"Cantidad inválida: en «{contenedor.nombre}» quedan {libre} espacios.")
        notas = (notas or "").strip()[:200]

        alertas = self.alertas_para(especie, contenedor)
        cultivo = Cultivo(None, especie, contenedor_id, fecha_siembra, cantidad, notas)
        return replace(cultivo, id=self.repo.guardar_cultivo(cultivo)), alertas

    def eliminar_cultivo(self, cultivo_id: int) -> None:
        if not self.repo.eliminar_cultivo(cultivo_id):
            raise ErrorValidacion("El cultivo no existe.")

    # --- Razonamiento lógico ----------------------------------------------
    def _base_actual(self):
        return con_huerto(self.base, self.contenedores(), self.repo.listar_cultivos())

    def alertas_para(self, especie: str, contenedor: Contenedor) -> list[str]:
        """Qué diría el motor lógico si se agrega ``especie`` a ``contenedor``."""
        base = self._base_actual()
        nombre = self.catalogo[especie].nombre
        alertas = [
            f"{nombre} no se lleva bien con {self.catalogo[r['Y']].nombre}, "
            f"que ya está en «{contenedor.nombre}»."
            for r in base.consultar("rival_en", contenedor.id, especie, Var("Y"))
        ]
        if not base.existe("tolera", especie, contenedor.luz):
            alertas.append(f"{nombre} no tolera luz «{contenedor.luz}».")
        return alertas

    def analizar(self, contenedor_id: int) -> dict:
        contenedor = self.contenedor(contenedor_id)
        base = self._base_actual()
        X, Y, Z = Var("X"), Var("Y"), Var("Z")
        return {
            "contenedor": contenedor,
            "especies": sorted({r["X"] for r in base.consultar("en", contenedor.id, X)}),
            "beneficios": _pares_unicos(base.consultar("beneficio", contenedor.id, X, Y), "X", "Y"),
            "problemas": _pares_unicos(base.consultar("problema", contenedor.id, X, Y), "X", "Y"),
            "luz_inadecuada": [r["X"] for r in base.consultar("luz_inadecuada", contenedor.id, X)],
            "recomendadas": sorted(r["Z"] for r in base.consultar("recomendada", contenedor.id, Z)),
            "vulnerables": self._vulnerables(base, contenedor.id),
        }

    @staticmethod
    def _vulnerables(base, contenedor_id: int) -> list[tuple[str, str, list[str]]]:
        """[(especie, plaga, [plantas que la protegerían])] según la regla vulnerable/5."""
        X, P, Y = Var("X"), Var("P"), Var("Y")
        agrupado: dict[tuple[str, str], set[str]] = {}
        for r in base.consultar("vulnerable", contenedor_id, X, P, Y):
            agrupado.setdefault((r["X"], r["P"]), set()).add(r["Y"])
        return [(x, p, sorted(ys)) for (x, p), ys in sorted(agrupado.items())]

    def comparar(self, a: str, b: str) -> dict:
        if a not in self.catalogo or b not in self.catalogo:
            raise ErrorValidacion("Elige dos especies del catálogo.")
        if a == b:
            raise ErrorValidacion("Elige dos especies distintas.")
        if self.base.existe("conflicto", a, b):
            veredicto = "conflicto"
        elif self.base.existe("compatible", a, b):
            veredicto = "compatible"
        else:
            veredicto = "neutral"
        return {"a": a, "b": b, "veredicto": veredicto,
                "misma_familia": self.base.existe("misma_familia", a, b)}

    def companeras_de(self, especie: str) -> dict[str, list[str]]:
        Y = Var("Y")
        return {
            "amigas": sorted(r["Y"] for r in self.base.consultar("compatible", especie, Y)),
            "evitar": sorted(r["Y"] for r in self.base.consultar("conflicto", especie, Y)),
        }

    # --- Explorar, identificar y diagnosticar -----------------------------
    def explorar(self, texto: str = "", tipo: str = "", luz: str = "", familia: str = "", orden: str = "nombre"):
        return ex.buscar_especies(self.catalogo.values(), self.fichas, texto, tipo, luz, familia, orden)

    def familias(self) -> list[tuple[str, list]]:
        return ex.agrupar_por_familia(self.catalogo.values())

    def identificar(self, respuestas: dict[str, str]) -> list[ex.Resultado]:
        """Ranking de especies según los rasgos elegidos (consulta rasgo/3)."""
        elegidos = {a: v for a, v in respuestas.items() if a in RASGOS and v in RASGOS[a][1]}
        if not elegidos:
            raise ErrorValidacion("Marca al menos una característica de la planta.")
        E = Var("E")
        conjuntos = [{r["E"] for r in self.base.consultar("rasgo", E, a, v)} for a, v in elegidos.items()]
        return ex.ranking(ex.contar_coincidencias(conjuntos), lambda _, n: n / len(elegidos))

    def diagnosticar(self, sintomas: list[str], especie: str = "") -> list[ex.Resultado]:
        """Ranking de plagas según síntomas (consulta sintoma/2 y afecta/2)."""
        sintomas = sorted(set(sintomas))
        if not sintomas:
            raise ErrorValidacion("Marca al menos un síntoma.")
        if not set(sintomas) <= SINTOMAS.keys():
            raise ErrorValidacion("Hay un síntoma desconocido.")
        if especie and especie not in self.catalogo:
            raise ErrorValidacion("Elige una especie del catálogo.")
        P = Var("P")
        conjuntos = [{r["P"] for r in self.base.consultar("sintoma", P, s)} for s in sintomas]
        conteo = ex.contar_coincidencias(conjuntos)
        if especie:
            conteo = Counter({p: n for p, n in conteo.items() if self.base.existe("afecta", p, especie)})
        # Coeficiente de Dice: premia coincidir con los síntomas elegidos y con los propios de la plaga.
        return ex.ranking(conteo, lambda p, n: 2 * n / (len(sintomas) + len(self.plagas[p].sintomas)))

    def ficha(self, clave: str) -> dict:
        if clave not in self.catalogo:
            raise ErrorValidacion("Esa especie no está en el catálogo.")
        P, Y = Var("P"), Var("Y")
        aliadas: dict[str, set[str]] = {}
        for r in self.base.consultar("aliada_contra", clave, P, Y):
            aliadas.setdefault(r["P"], set()).add(r["Y"])
        return {
            "especie": self.catalogo[clave],
            "ficha": self.fichas[clave],
            "relaciones": self.companeras_de(clave),
            "plagas": sorted(r["P"] for r in self.base.consultar("afecta", P, clave)),
            "aliadas": {p: sorted(ys) for p, ys in aliadas.items()},
            "parecidas": ex.parecidas(clave, self.fichas),
            "siembras": [s for s in self.siembras() if s.especie.clave == clave],
            "observaciones": diario.filtrar(self.observaciones(), especie=clave)[:5],
        }

    def ficha_plaga(self, clave: str) -> dict:
        if clave not in self.plagas:
            raise ErrorValidacion("Esa plaga no está en el catálogo.")
        plaga = self.plagas[clave]
        return {
            "plaga": plaga,
            "en_riesgo": [s for s in self.siembras() if s.especie.clave in plaga.afecta],
            "observaciones": [o for o in self.observaciones() if o.plaga == clave][:5],
        }

    # --- Diario de observaciones -------------------------------------------
    def observaciones(self) -> list[Observacion]:
        return self.repo.listar_observaciones()

    def registrar_observacion(self, fecha: str, especie: str, tipo: str, nota: str,
                              gramos=0, plaga: str = "", contenedor_id=None) -> Observacion:
        if especie not in self.catalogo:
            raise ErrorValidacion("Elige una especie del catálogo.")
        if tipo not in TIPOS_OBSERVACION:
            raise ErrorValidacion("Elige un tipo de observación válido.")
        try:
            fecha_obs = date.fromisoformat(fecha)
        except (TypeError, ValueError):
            raise ErrorValidacion("La fecha no es válida (usa AAAA-MM-DD).") from None
        hoy = self.hoy()
        if fecha_obs > hoy:
            raise ErrorValidacion("No puedes registrar observaciones en el futuro.")
        if fecha_obs < hoy - timedelta(days=730):
            raise ErrorValidacion("La observación es de hace más de dos años.")
        nota = " ".join((nota or "").split())
        if not 3 <= len(nota) <= 300:
            raise ErrorValidacion("La nota debe tener entre 3 y 300 caracteres.")
        try:
            gramos = int(gramos or 0)
        except (TypeError, ValueError):
            raise ErrorValidacion("Los gramos deben ser un número entero.") from None
        if tipo == "cosecha" and not 1 <= gramos <= 20000:
            raise ErrorValidacion("Indica cuántos gramos cosechaste (entre 1 y 20 000).")
        gramos = gramos if tipo == "cosecha" else 0
        plaga = (plaga or None) if tipo == "plaga" else None
        if plaga is not None and plaga not in self.plagas:
            raise ErrorValidacion("Elige una plaga del catálogo.")
        if contenedor_id in (None, ""):
            contenedor_id = None
        else:
            try:
                contenedor_id = int(contenedor_id)
            except (TypeError, ValueError):
                raise ErrorValidacion("El contenedor no existe.") from None
            self.contenedor(contenedor_id)
        obs = Observacion(None, fecha_obs, especie, tipo, nota, gramos, plaga, contenedor_id)
        return replace(obs, id=self.repo.guardar_observacion(obs))

    def eliminar_observacion(self, observacion_id: int) -> None:
        if not self.repo.eliminar_observacion(observacion_id):
            raise ErrorValidacion("La observación no existe.")

    def diario(self, especie: str = "", tipo: str = "") -> dict:
        todas = self.observaciones()
        filtradas = diario.filtrar(todas, especie, tipo)
        return {
            "meses": diario.por_mes(filtradas),
            "total": len(filtradas),
            "por_tipo": diario.conteo_por_tipo(todas),
            "cosechas": diario.cosecha_por_especie(todas),
            "gramos": diario.gramos_totales(todas),
        }

    # --- Calendario y panel -----------------------------------------------
    def calendario(self, dias: int = 14) -> dict:
        if not 1 <= dias <= 60:
            raise ErrorValidacion("El periodo debe estar entre 1 y 60 días.")
        hoy = self.hoy()
        tareas = cal.tareas_del_periodo(self.siembras(), hoy, dias)
        return {"desde": hoy, "dias": dias, "agenda": cal.agrupar_por_fecha(tareas),
                "litros": cal.litros_totales(tareas)}

    def panel(self) -> dict:
        hoy = self.hoy()
        siembras = self.siembras()
        tareas_hoy = cal.tareas_del_periodo(siembras, hoy, 1)
        problemas = sum(len(self.analizar(c.id)["problemas"]) for c in self.contenedores())
        return {
            "hoy": hoy,
            "total_plantas": sum(s.cultivo.cantidad for s in siembras),
            "total_cultivos": len(siembras),
            "total_contenedores": len(self.contenedores()),
            "tareas_hoy": tareas_hoy,
            "litros_hoy": cal.litros_totales(tareas_hoy),
            "proximas": [(s, cal.dias_restantes(s, hoy), cal.progreso(s, hoy))
                         for s in cal.proximas_cosechas(siembras, hoy)],
            "listas": [s for s in siembras if cal.dias_restantes(s, hoy) < 0],
            "problemas": problemas,
            "observaciones": self.observaciones()[:4],
        }

    def inicio(self) -> dict:
        hoy = self.hoy()
        observaciones = self.observaciones()
        return {
            "hoy": hoy,
            "total_especies": len(self.catalogo),
            "total_familias": len(self.familias()),
            "total_plagas": len(self.plagas),
            "total_hechos": self.base.total_hechos(),
            "total_reglas": len(self.base.reglas()),
            "este_mes": sorted(ex.para_sembrar_en(self.fichas, hoy.month), key=lambda c: self.catalogo[c].nombre),
            "familias": self.familias(),
            "observaciones": observaciones[:6],
            "total_observaciones": len(observaciones),
        }
