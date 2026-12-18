# ETL Reportes de Ventas

Pipeline modular en Python para consolidar archivos de ventas (CSV y Excel) con datos sucios, separar registros inválidos en una bitácora de incidencias y generar un reporte maestro listo para revisión.

## Arquitectura


etl_reportes/
├── config/          # Configuración y rutas base con pathlib
├── data/
│   ├── raw/         # Archivos de entrada (ignorados en git)
│   ├── processed/   # Respaldos/procesados (ignorados en git)
│   └── output/      # Reporte maestro, incidencias y resumen
├── src/
│   ├── extract.py   # Lectura de CSV/Excel, encoding y normalización de columnas
│   ├── transform.py # Limpieza fila a fila, fechas, montos y deduplicación
│   └── load.py      # Escritura idempotente, incidencias y resumen ejecutivo
├── tests/           # Pruebas unitarias con pytest
├── main.py          # Orquestador del pipeline
├── setup_demo.py    # Generador de datos de prueba
└── pyproject.toml   # Configuración de pytest y rutas

## Requisitos e instalacion

python -m venv .venv
.venv\Scripts\activate      # Windows (PowerShell)
pip install -r requirements.txt
pip install pytest


# Uso

## Generar datos de prueba

python setup_demo.py

## Ejecutar el pipeline

python main.py

## Correr Pruebas

pytest -v

# 

