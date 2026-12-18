# ETL Reportes de Ventas

Pipeline modular en Python para consolidar archivos de ventas (CSV y Excel) con datos sucios, separar registros inválidos en una bitácora de incidencias y generar un reporte maestro listo para revisión.

## Arquitectura

```text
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
```

## Requisitos e instalación

```powershell
python -m venv .venv
.venv\Scripts\activate      # Windows (PowerShell)
pip install -r requirements.txt
```

## Uso

### Generar datos de prueba

```powershell
python setup_demo.py
```

### Ejecutar el pipeline

```powershell
python main.py
```

### Correr pruebas

```powershell
pytest -v
```

## Salidas generadas

* `data/output/reporte_maestro.xlsx`: ventas válidas consolidadas y deduplicadas con `archivo_origen`.
* `data/output/incidencias.csv`: filas rechazadas con detalle del error y trazabilidad del archivo.
* `data/output/resumen_ejecutivo.txt`: métricas rápidas de la corrida.

## Limitaciones y próximos pasos

* El parseo de fechas y monedas cubre formatos comunes (US/LATAM y `%Y-%m-%d` / `%d/%m/%Y`), pero requiere reglas explícitas si entran divisas múltiples.
* Pendiente aplicar formato de fecha nativo (`YYYY-MM-DD`) y orden fijo de columnas al exportar el Excel.
* Falta agregar un flujo CI (GitHub Actions) para ejecutar `pytest` en cada commit.
