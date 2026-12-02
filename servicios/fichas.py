"""Fichas descriptivas de cada especie y rasgos para identificarlas.

Son datos inmutables (tuplas y NamedTuple). Los rasgos se cargan como
hechos ``rasgo(Especie, Atributo, Valor)`` en la base de conocimiento.
"""
from __future__ import annotations

from typing import NamedTuple

MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic")
TODO_EL_ANIO = tuple(range(1, 13))


class Ficha(NamedTuple):
    cientifico: str
    emoji: str
    descripcion: str
    comestible: str
    siembra: str            # "directa" o "almácigo"
    dificultad: str         # "fácil", "media" o "exigente"
    meses: tuple[int, ...]  # meses recomendados para sembrar en Lima
    rasgos: dict[str, str]


# Atributo -> (pregunta, {valor: etiqueta}). El orden se respeta en el formulario.
RASGOS: dict[str, tuple[str, dict[str, str]]] = {
    "parte": ("¿Qué parte se come?", {
        "fruto": "El fruto", "hoja": "Las hojas", "raiz": "La raíz",
        "bulbo": "El bulbo o tallo", "tuberculo": "Un tubérculo", "vaina": "La vaina"}),
    "hoja": ("¿Cómo son sus hojas?", {
        "entera": "Enteras, de borde simple", "dividida": "Finamente divididas",
        "compuesta": "Compuestas por varios folíolos", "trifoliada": "De tres en tres",
        "cinta": "Largas, como cintas o tubos"}),
    "flor": ("¿De qué color es la flor?", {
        "amarilla": "Amarilla", "blanca": "Blanca", "morada": "Morada o lila", "verde": "Verdosa, casi invisible"}),
    "porte": ("¿Cómo crece?", {
        "erguida": "Erguida, como un arbusto", "roseta": "En roseta, pegada al suelo",
        "trepadora": "Trepa o necesita tutor", "rastrera": "Se extiende con estolones"}),
    "aroma": ("¿Huele al frotar una hoja?", {"si": "Sí, aroma intenso", "no": "No, casi nada"}),
}

FICHAS: dict[str, Ficha] = {
    "tomate": Ficha(
        "Solanum lycopersicum var. cerasiforme", "🍅",
        "Variedad de frutos pequeños y dulces, muy productiva en macetas grandes. Crece sin parar si "
        "se le da un tutor y se le quitan los brotes laterales.",
        "Frutos maduros", "almácigo", "media", (8, 9, 10, 11, 12, 1, 2),
        {"parte": "fruto", "hoja": "compuesta", "flor": "amarilla", "porte": "trepadora", "aroma": "si"}),
    "aji": Ficha(
        "Capsicum baccatum", "🌶️",
        "Ají emblemático de la cocina peruana. Es lento al inicio y pide calor y sol directo; "
        "una sola planta abastece una cocina por meses.",
        "Frutos verdes o maduros", "almácigo", "media", (9, 10, 11, 12),
        {"parte": "fruto", "hoja": "entera", "flor": "blanca", "porte": "erguida", "aroma": "no"}),
    "papa": Ficha(
        "Solanum tuberosum subsp. andigena", "🥔",
        "Las papas nativas se adaptan bien a sacos o bancales profundos. Se aporca la tierra "
        "sobre el tallo a medida que crece para que formen más tubérculos.",
        "Tubérculos", "directa", "media", (4, 5, 6, 7),
        {"parte": "tuberculo", "hoja": "compuesta", "flor": "morada", "porte": "erguida", "aroma": "no"}),
    "pepino": Ficha(
        "Cucumis sativus", "🥒",
        "Trepadora de crecimiento rápido que agradece una malla o cordel. Necesita riego "
        "constante: si le falta agua, los frutos salen amargos.",
        "Frutos tiernos", "directa", "media", (10, 11, 12, 1, 2, 3),
        {"parte": "fruto", "hoja": "entera", "flor": "amarilla", "porte": "trepadora", "aroma": "no"}),
    "fresa": Ficha(
        "Fragaria × ananassa", "🍓",
        "Ideal para jardineras colgantes. Produce estolones (tallos rastreros) que enraízan "
        "y dan plantas nuevas gratis.",
        "Frutos", "almácigo", "media", (3, 4, 5, 6),
        {"parte": "fruto", "hoja": "trifoliada", "flor": "blanca", "porte": "rastrera", "aroma": "no"}),
    "lechuga": Ficha(
        "Lactuca sativa", "🥬",
        "La hortaliza más agradecida para empezar. Se puede cosechar hoja por hoja desde "
        "afuera hacia adentro y la planta sigue produciendo.",
        "Hojas", "almácigo", "fácil", TODO_EL_ANIO,
        {"parte": "hoja", "hoja": "entera", "flor": "amarilla", "porte": "roseta", "aroma": "no"}),
    "espinaca": Ficha(
        "Spinacia oleracea", "🍃",
        "Prefiere el fresco del invierno limeño; con calor espiga rápido. Tolera bien la "
        "media sombra de patios y ventanas.",
        "Hojas", "directa", "fácil", (4, 5, 6, 7, 8, 9),
        {"parte": "hoja", "hoja": "entera", "flor": "verde", "porte": "roseta", "aroma": "no"}),
    "zanahoria": Ficha(
        "Daucus carota subsp. sativus", "🥕",
        "Necesita sustrato suelto y profundo, sin piedras. Las variedades cortas o redondas "
        "funcionan mejor en macetas.",
        "Raíz", "directa", "media", TODO_EL_ANIO,
        {"parte": "raiz", "hoja": "dividida", "flor": "blanca", "porte": "roseta", "aroma": "si"}),
    "rabanito": Ficha(
        "Raphanus sativus", "🌱",
        "El cultivo más rápido del huerto: en cuatro semanas está listo. Perfecto para "
        "aprovechar espacios entre plantas lentas.",
        "Raíz y hojas tiernas", "directa", "fácil", TODO_EL_ANIO,
        {"parte": "raiz", "hoja": "entera", "flor": "morada", "porte": "roseta", "aroma": "no"}),
    "cebolla": Ficha(
        "Allium fistulosum", "🧅",
        "Se corta a ras y vuelve a brotar varias veces. Se puede iniciar con la base de una "
        "cebolla china comprada en el mercado.",
        "Tallos y hojas", "directa", "fácil", TODO_EL_ANIO,
        {"parte": "bulbo", "hoja": "cinta", "flor": "blanca", "porte": "erguida", "aroma": "si"}),
    "ajo": Ficha(
        "Allium sativum", "🧄",
        "Se siembra diente por diente con la punta hacia arriba. Es lento, pero casi no tiene "
        "plagas y ahuyenta a varias de ellas.",
        "Bulbo (cabeza)", "directa", "fácil", (4, 5, 6),
        {"parte": "bulbo", "hoja": "cinta", "flor": "blanca", "porte": "erguida", "aroma": "si"}),
    "vainita": Ficha(
        "Phaseolus vulgaris", "🫛",
        "Leguminosa que fija nitrógeno en el suelo y mejora la tierra para el siguiente "
        "cultivo. Las variedades de enrame necesitan tutor.",
        "Vainas tiernas", "directa", "fácil", (9, 10, 11, 12, 1, 2, 3),
        {"parte": "vaina", "hoja": "trifoliada", "flor": "blanca", "porte": "trepadora", "aroma": "no"}),
    "albahaca": Ficha(
        "Ocimum basilicum", "🌿",
        "Aromática de verano que acompaña muy bien al tomate. Hay que cortar las flores para "
        "que siga dando hojas.",
        "Hojas", "almácigo", "fácil", (9, 10, 11, 12, 1, 2, 3),
        {"parte": "hoja", "hoja": "entera", "flor": "blanca", "porte": "erguida", "aroma": "si"}),
    "hierbabuena": Ficha(
        "Mentha spicata", "🌱",
        "Invasora: sus raíces colonizan todo el contenedor, por eso conviene darle una "
        "maceta propia. Soporta bien la sombra.",
        "Hojas", "directa", "fácil", TODO_EL_ANIO,
        {"parte": "hoja", "hoja": "entera", "flor": "morada", "porte": "rastrera", "aroma": "si"}),
    "perejil": Ficha(
        "Petroselinum crispum", "🌿",
        "Germina despacio (hasta tres semanas), pero luego dura muchos meses. Remojar las "
        "semillas una noche acelera la germinación.",
        "Hojas", "directa", "fácil", TODO_EL_ANIO,
        {"parte": "hoja", "hoja": "dividida", "flor": "amarilla", "porte": "roseta", "aroma": "si"}),
    "culantro": Ficha(
        "Coriandrum sativum", "🌿",
        "Imprescindible en la cocina peruana. Con calor florece pronto, así que conviene "
        "sembrar poco cada dos o tres semanas.",
        "Hojas y semillas", "directa", "fácil", (4, 5, 6, 7, 8, 9, 10),
        {"parte": "hoja", "hoja": "dividida", "flor": "blanca", "porte": "roseta", "aroma": "si"}),
}


def etiqueta_rasgo(atributo: str, valor: str) -> str:
    return RASGOS[atributo][1].get(valor, valor)


def meses_texto(meses: tuple[int, ...]) -> str:
    if len(meses) == 12:
        return "todo el año"
    return ", ".join(MESES[m - 1] for m in meses)
