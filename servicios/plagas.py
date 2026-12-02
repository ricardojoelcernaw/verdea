"""Catálogo de plagas y enfermedades comunes en huertos urbanos de Lima.

Cada plaga se carga en la base lógica como hechos ``sintoma(P, S)``,
``afecta(P, Especie)`` y ``ahuyenta(Especie, P)``.
"""
from __future__ import annotations

from typing import NamedTuple

TIPOS_PLAGA = {"insecto": "Insecto", "acaro": "Ácaro", "molusco": "Molusco", "hongo": "Hongo"}

SINTOMAS: dict[str, str] = {
    "hojas_pegajosas": "Hojas pegajosas o brillantes (melaza)",
    "hojas_enrolladas": "Hojas enrolladas o deformadas",
    "insectos_brotes": "Pequeños insectos verdes o negros en los brotes",
    "nube_blanca": "Nubecilla de insectos blancos al mover la planta",
    "punteado": "Punteado amarillo o plateado en las hojas",
    "telaranas": "Telarañas finas en el envés de las hojas",
    "polvo_blanco": "Polvo blanco, como talco, sobre las hojas",
    "manchas_anillos": "Manchas marrones con anillos concéntricos",
    "manchas_pelusa": "Manchas amarillas arriba y pelusa gris debajo",
    "agujeros": "Agujeros grandes o bordes comidos",
    "baba": "Rastro brillante de baba en hojas o maceta",
    "galerias": "Líneas serpenteantes dentro de la hoja",
    "marchitez": "Planta marchita aunque la tierra está húmeda",
    "tallo_blando": "Base del tallo oscura o blanda",
    "pustulas": "Pústulas anaranjadas o marrones en las hojas",
    "frutos_danados": "Frutos perforados o con manchas hundidas",
    "hojas_bajas_amarillas": "Hojas de abajo amarillentas",
}


class Plaga(NamedTuple):
    clave: str
    nombre: str
    cientifico: str
    tipo: str
    icono: str
    descripcion: str
    sintomas: tuple[str, ...]
    afecta: tuple[str, ...]
    ahuyentan: tuple[str, ...]   # especies que la repelen o atraen a sus enemigos naturales
    tratamiento: tuple[str, ...]
    prevencion: str


PLAGAS: dict[str, Plaga] = {p.clave: p for p in (
    Plaga("pulgon", "Pulgón", "Aphididae", "insecto", "🐜",
          "Insectos diminutos que forman colonias en los brotes tiernos y chupan la savia. "
          "Se multiplican muy rápido con el calor.",
          ("insectos_brotes", "hojas_pegajosas", "hojas_enrolladas"),
          ("lechuga", "aji", "tomate", "pepino", "vainita", "espinaca", "fresa", "papa"),
          ("ajo", "cebolla", "culantro"),
          ("Retirar con un chorro de agua a presión.",
           "Pulverizar jabón potásico (10 ml por litro) al atardecer.",
           "Favorecer a las mariquitas, que los devoran."),
          "Evitar el exceso de abono nitrogenado, que produce brotes blandos."),
    Plaga("mosca_blanca", "Mosca blanca", "Trialeurodes vaporariorum", "insecto", "🪰",
          "Pequeña mosca que vive en el envés de las hojas. Debilita la planta y deja melaza "
          "donde crecen hongos negros.",
          ("nube_blanca", "hojas_pegajosas", "hojas_bajas_amarillas"),
          ("tomate", "aji", "pepino", "vainita", "fresa"),
          ("albahaca",),
          ("Colgar trampas cromáticas amarillas.",
           "Aplicar aceite de neem cada 7 días.",
           "Lavar el envés de las hojas con jabón potásico."),
          "Revisar el envés de las hojas de plantas nuevas antes de llevarlas al huerto."),
    Plaga("arana_roja", "Arañita roja", "Tetranychus urticae", "acaro", "🕷️",
          "Ácaro casi invisible que prospera en ambientes secos y calurosos. Deja las hojas "
          "descoloridas y cubiertas de telarañas.",
          ("punteado", "telaranas"),
          ("fresa", "pepino", "vainita", "tomate", "aji"),
          ("ajo",),
          ("Pulverizar agua sobre el envés para subir la humedad.",
           "Aplicar azufre mojable (fuera de las horas de sol).",
           "Retirar las hojas más afectadas."),
          "Mantener la humedad ambiental y no dejar que la planta pase sed."),
    Plaga("trips", "Trips", "Thysanoptera", "insecto", "🦟",
          "Insectos alargados que raspan las hojas y dejan un brillo plateado. Transmiten virus.",
          ("punteado", "hojas_enrolladas"),
          ("cebolla", "ajo", "pepino", "aji", "tomate"),
          ("albahaca",),
          ("Colocar trampas cromáticas azules.",
           "Aplicar aceite de neem o jabón potásico."),
          "Eliminar malezas cercanas, donde se refugian."),
    Plaga("minador", "Minador de hojas", "Liriomyza huidobrensis", "insecto", "🐛",
          "Larva de una mosca que vive dentro de la hoja y cava galerías mientras se alimenta.",
          ("galerias",),
          ("lechuga", "espinaca", "tomate", "vainita", "papa"),
          (),
          ("Arrancar y desechar las hojas con galerías.",
           "Colgar trampas amarillas para los adultos."),
          "Cubrir los cultivos jóvenes con malla antiinsectos."),
    Plaga("caracol", "Caracoles y babosas", "Gastropoda", "molusco", "🐌",
          "Salen de noche o con humedad y devoran hojas tiernas. Dejan rastro de baba.",
          ("agujeros", "baba"),
          ("lechuga", "espinaca", "fresa", "vainita", "albahaca", "perejil"),
          (),
          ("Recogerlos a mano al anochecer.",
           "Rodear la base con cáscara de huevo triturada o ceniza.",
           "Colocar trampas con cerveza enterradas a ras del suelo."),
          "No regar de noche y retirar hojas caídas donde se esconden."),
    Plaga("gusano", "Gusano cogollero", "Spodoptera frugiperda", "insecto", "🐛",
          "Oruga de polilla que come hojas y perfora frutos. Suele esconderse en el cogollo.",
          ("agujeros", "frutos_danados"),
          ("tomate", "aji", "lechuga", "vainita", "papa"),
          ("culantro", "perejil"),
          ("Retirar las orugas a mano.",
           "Aplicar Bacillus thuringiensis, un insecticida biológico."),
          "Dejar florecer algo de culantro o perejil: atraen avispas que parasitan a las orugas."),
    Plaga("oidio", "Oídio", "Erysiphales", "hongo", "🍄",
          "Hongo que cubre las hojas con un polvo blanco. Aparece con días templados, "
          "humedad alta y poca ventilación.",
          ("polvo_blanco", "hojas_bajas_amarillas"),
          ("pepino", "fresa", "tomate", "vainita", "perejil", "aji"),
          (),
          ("Pulverizar bicarbonato de sodio (5 g por litro).",
           "Pulverizar leche diluida en agua (1 a 9).",
           "Aplicar azufre en polvo en casos fuertes."),
          "Dejar espacio entre plantas para que circule el aire."),
    Plaga("mildiu", "Mildiu", "Peronosporaceae", "hongo", "🍂",
          "Enfermedad favorecida por la neblina y la humedad del invierno limeño. "
          "Avanza rápido si las hojas pasan mojadas mucho tiempo.",
          ("manchas_pelusa", "hojas_bajas_amarillas"),
          ("lechuga", "pepino", "cebolla", "papa", "tomate", "albahaca", "espinaca"),
          (),
          ("Retirar y desechar las hojas afectadas (no al compost).",
           "Aplicar caldo bordelés u otro fungicida a base de cobre."),
          "Regar en la base y por la mañana, nunca sobre las hojas."),
    Plaga("alternaria", "Tizón temprano", "Alternaria solani", "hongo", "🟤",
          "Manchas oscuras con anillos que empiezan en las hojas viejas y suben por la planta.",
          ("manchas_anillos", "hojas_bajas_amarillas", "frutos_danados"),
          ("tomate", "papa", "zanahoria", "aji"),
          (),
          ("Cortar las hojas bajas afectadas.",
           "Aplicar un fungicida cúprico cada 10 días."),
          "Rotar: no sembrar solanáceas en el mismo sustrato dos temporadas seguidas."),
    Plaga("roya", "Roya", "Pucciniales", "hongo", "🟠",
          "Hongo que forma pústulas de polvo anaranjado. Se dispersa con el viento y el agua.",
          ("pustulas", "hojas_bajas_amarillas"),
          ("ajo", "cebolla", "vainita", "hierbabuena"),
          (),
          ("Retirar las hojas con pústulas.",
           "Aplicar azufre o un preparado de cola de caballo."),
          "Evitar mojar las hojas y no apretar demasiado las plantas."),
    Plaga("pudricion", "Pudrición de raíz", "Pythium / Fusarium", "hongo", "🥀",
          "Hongos del suelo que atacan raíces encharcadas. Es el problema más común en macetas "
          "sin buen drenaje.",
          ("marchitez", "tallo_blando", "hojas_bajas_amarillas"),
          ("albahaca", "tomate", "aji", "pepino", "fresa", "perejil", "culantro", "papa"),
          (),
          ("Suspender el riego hasta que la tierra seque.",
           "Trasplantar a sustrato nuevo y cortar las raíces oscuras."),
          "Usar macetas con agujeros y una capa de drenaje; respetar el calendario de riego."),
)}


def plagas_ordenadas() -> list[Plaga]:
    return sorted(PLAGAS.values(), key=lambda p: p.nombre)
