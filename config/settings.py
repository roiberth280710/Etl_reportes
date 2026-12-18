from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = DATA_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

EXPECTED_COLUMNS = ["fecha", "producto", "monto", "vendedor"]
BUSINESS_KEY_COLUMNS = ["fecha", "producto", "monto", "vendedor"]

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y"]
DEFAULT_CURRENCY_SYMBOL = "$"
MIN_VALID_DATE = "2020-01-01"

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
CSV_ENCODINGS = ("utf-8", "utf-8-sig", "cp1252", "latin-1")

MASTER_REPORT_NAME = "reporte_maestro.xlsx"
EXECUTIVE_SUMMARY_NAME = "resumen_ejecutivo.txt"
INCIDENTS_REPORT_NAME = "incidencias.csv"


def ensure_dirs() -> None:
    for folder in (RAW_DIR, PROCESSED_DIR, OUTPUT_DIR, LOGS_DIR):
        folder.mkdir(parents=True, exist_ok=True)