
# ERALY — Gestión porcina (tipo Porcitec)

Proyecto Django modular, responsive y en español. Incluye:
- Entrada de datos (rápida y por lotes) — *placeholders listos para conectar*
- Archivos de animales (Hembras, Machos, Individuos, Semen)
- Grupos / Lotes
- Informes con gráficas dinámicas (líneas, barras y pastel con Plotly)
- Preferencias de interfaz (menú lateral / inferior / grid)
- Panel de control (KPIs) y páginas base

## Requisitos
- Python 3.10+
- pip

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # opcional
python manage.py runserver
```
Abrir: http://127.0.0.1:8000

## Estructura
- `eraly/` (proyecto)
- `apps/` módulos:
  - `core` (inicio, dashboard, navegación)
  - `prefs` (preferencias UI por usuario)
  - `animals` (modelos y vistas de Hembras, Machos, Individuos, Semen)
  - `groups` (grupos/lotes)
  - `dataentry` (entrada rápida y por lotes)
  - `reports` (reportes y gráficas)
  - `finances` (catálogos básicos: proveedores, compradores, cuentas)
- `templates/` y `static/` globales

> Nota: el dominio funcional está preparado y documentado en español para iterar con toda la información que compartiste. Las pantallas claves existen y están cableadas; los modelos incluyen los campos base y se pueden extender.
