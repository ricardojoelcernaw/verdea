# 🌱 Verdea — Planificador de huertos urbanos

Proyecto final · Lenguajes de Programación (100000SI68) · UTP 2026-2

**App en línea:** <https://verdea-gz5g.onrender.com>

Verdea ayuda a quien cultiva en casa (balcones, azoteas, ventanas) a **identificar plantas**,
**diagnosticar plagas**, decidir **qué plantas pueden compartir maceta**, **cuándo regar** y
**cuándo cosechar**, y llevar un **diario de observaciones**. La experiencia de explorar e
identificar se inspira en portales de ciencia ciudadana como Pl@ntNet. Combina tres paradigmas:

| Paradigma | Dónde | Para qué |
|---|---|---|
| **Lógico** | `logica/motor.py`, `logica/base_huerto.py` | Motor tipo Prolog (unificación, backtracking, negación como fallo) que identifica especies por rasgos, diagnostica plagas por síntomas y deduce compatibilidades, riesgos y recomendaciones. |
| **Funcional** | `servicios/calendario.py`, `explorador.py`, `diario.py` | Funciones puras, `map`/`filter`/`reduce`, generadores, `groupby`, composición de predicados y tuplas inmutables para riegos, búsquedas, puntajes y estadísticas. |
| **Orientado a objetos** | `modelos/` | Herencia y polimorfismo: `Especie → Hortaliza / Aromatica / DeFruto` y `Contenedor → Maceta / Jardinera / Bancal`. |

## Funcionalidades

- **RF01** Registrar contenedores (tipo, luz, capacidad) con validación.
- **RF02** Registrar siembras; el motor lógico alerta si la planta choca con sus vecinas o con la luz.
- **RF03** Analizar un contenedor: asociaciones favorables, conflictos y especies recomendadas.
- **RF04** Calendario de riegos y cosechas ajustado a especie, contenedor y estación (Lima).
- **RF05** Panel con resumen del día y próximas cosechas.
- **RF06** Ver la base de conocimiento (reglas en notación Prolog) y consultar una especie.
- **RF07** Identificar una planta respondiendo preguntas (parte comestible, hojas, flor, porte, aroma) con ranking por coincidencia.
- **RF08** Explorar especies y familias: buscador, filtros (tipo, luz, familia), orden y ficha completa de cada especie.
- **RF09** Diagnosticar plagas y enfermedades por síntomas; catálogo de 12 plagas con tratamiento ecológico y plantas aliadas.
- **RF10** Diario de observaciones (crecimiento, floración, cosecha, plagas) con filtros y cosecha acumulada.
- **RF11** API JSON pública: `/api/especies`, `/api/especies/<clave>`, `/api/identificar`.

## Ejecutar en tu computadora

Requisitos: Python 3.12+.

```powershell
cd Verdea
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Abrir <http://127.0.0.1:5000>. La primera vez se carga un huerto de demostración.

## Pruebas

```powershell
python -m unittest discover -s pruebas -t . -v
```

32 pruebas: motor lógico, cálculos funcionales, reglas de negocio (CP01–CP08), API y rutas web.

## Estructura

```
Verdea/
├── main.py                 Punto de entrada (python main.py / gunicorn main:app)
├── modelos/                Clases de dominio (POO)
│   ├── especie.py          Especie y subclases
│   ├── contenedor.py       Contenedor, subclases y fábrica
│   ├── cultivo.py          Siembra concreta (dataclass inmutable)
│   └── observacion.py      Entrada del diario
├── logica/                 Paradigma lógico
│   ├── motor.py            Unificación + encadenamiento hacia atrás
│   └── base_huerto.py      Hechos y reglas del huerto
├── servicios/
│   ├── catalogo.py         16 especies y relaciones (tuplas y diccionarios)
│   ├── fichas.py           Nombre científico, descripción y rasgos de cada especie
│   ├── plagas.py           12 plagas: síntomas, especies afectadas y tratamiento
│   ├── explorador.py       Búsqueda, filtros y puntajes (funcional)
│   ├── diario.py           Estadísticas del diario (funcional)
│   ├── calendario.py       Riegos y cosechas (funcional)
│   ├── huerto.py           GestorHuerto: validaciones y orquestación
│   ├── repositorio.py      Persistencia SQLite
│   └── semilla.py          Datos de demostración
├── interfaces/             Flask: rutas, plantillas Jinja y CSS
├── pruebas/                Pruebas unitarias (unittest)
├── requirements.txt
└── render.yaml             Configuración de despliegue
```

## Despliegue (Render, gratis)

1. Subir esta carpeta a un repositorio de GitHub.
2. En <https://render.com> → **New → Blueprint** → elegir el repositorio. Render lee `render.yaml`.
3. Esperar el build; la app queda en `https://verdea-xxxx.onrender.com`.

> En el plan gratuito la app “se duerme” tras 15 min sin visitas (el primer ingreso tarda ~1 min)
> y el disco se reinicia en cada despliegue: el huerto vuelve a los datos de demostración.
