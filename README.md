# 🌱 Verdea — Planificador de huertos urbanos

Proyecto final · Lenguajes de Programación (100000SI68) · UTP 2026-2

**App en línea:** <https://verdea-gz5g.onrender.com>

Verdea ayuda a quien cultiva en casa (balcones, azoteas, ventanas) a decidir **qué plantas
pueden compartir maceta**, **cuándo regar** y **cuándo cosechar**. Combina tres paradigmas:

| Paradigma | Dónde | Para qué |
|---|---|---|
| **Lógico** | `logica/motor.py`, `logica/base_huerto.py` | Motor tipo Prolog (unificación, backtracking, negación como fallo) que deduce compatibilidades, conflictos y recomendaciones a partir de hechos y reglas. |
| **Funcional** | `servicios/calendario.py` | Funciones puras, `map`/`filter`/`reduce`, generadores, `groupby` y tuplas inmutables para calcular riegos, litros y cosechas. |
| **Orientado a objetos** | `modelos/` | Herencia y polimorfismo: `Especie → Hortaliza / Aromatica / DeFruto` y `Contenedor → Maceta / Jardinera / Bancal`. |

## Funcionalidades

- **RF01** Registrar contenedores (tipo, luz, capacidad) con validación.
- **RF02** Registrar siembras; el motor lógico alerta si la planta choca con sus vecinas o con la luz.
- **RF03** Analizar un contenedor: asociaciones favorables, conflictos y especies recomendadas.
- **RF04** Calendario de riegos y cosechas ajustado a especie, contenedor y estación (Lima).
- **RF05** Panel con resumen del día y próximas cosechas.
- **RF06** Ver la base de conocimiento (reglas en notación Prolog) y consultar una especie.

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

18 pruebas: motor lógico, cálculos funcionales, reglas de negocio (CP01–CP04) y rutas web.

## Estructura

```
Verdea/
├── main.py                 Punto de entrada (python main.py / gunicorn main:app)
├── modelos/                Clases de dominio (POO)
│   ├── especie.py          Especie y subclases
│   ├── contenedor.py       Contenedor, subclases y fábrica
│   └── cultivo.py          Siembra concreta (dataclass inmutable)
├── logica/                 Paradigma lógico
│   ├── motor.py            Unificación + encadenamiento hacia atrás
│   └── base_huerto.py      Hechos y reglas del huerto
├── servicios/
│   ├── catalogo.py         16 especies y relaciones (tuplas y diccionarios)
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
