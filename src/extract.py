import logging
from pathlib import Path
from typing import Iterable
import pandas as pd

from config.settings import EXPECTED_COLUMNS

logger = logging.getLogger(__name__)


def _read_csv_with_fallback(path: Path) -> pd.DataFrame:
    encodings = ("utf-8", "utf-8-sig", "cp1252", "latin-1")
    last_error: Exception | None = None

    for enc in encodings:
        try:
            # sep=None con engine="python" infiere ',' o ';' automáticamente
            return pd.read_csv(path, encoding=enc, sep=None, engine="python")
        except UnicodeDecodeError as exc:
            last_error = exc

    if last_error is not None:
        raise last_error
    return pd.read_csv(path)


def load_file(
    file_path: str | Path,
    expected_columns: Iterable[str] = EXPECTED_COLUMNS,
) -> pd.DataFrame | None:
    """
    Carga un archivo CSV o Excel y valida que existan las columnas requeridas.
    Retorna un DataFrame con las columnas esperadas en orden, o None si falla.
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    if not path.is_file():
        logger.error("El archivo no existe o no es un archivo regular: %s", path)
        return None

    try:
        if ext == ".csv":
            df = _read_csv_with_fallback(path)
        elif ext == ".xlsx":
            df = pd.read_excel(path, engine="openpyxl")
        elif ext == ".xls":
            df = pd.read_excel(path)
        else:
            logger.warning("Extensión no soportada (%s) para el archivo %s", ext, path)
            return None

        normalized_cols = [str(col).strip().lower() for col in df.columns]
        if len(normalized_cols) != len(set(normalized_cols)):
            dupes = sorted({c for c in normalized_cols if normalized_cols.count(c) > 1})
            logger.error("Archivo %s rechazado. Columnas duplicadas tras normalizar: %s", path, dupes)
            return None

        df.columns = normalized_cols
        expected = [str(col).strip().lower() for col in expected_columns]

        missing_cols = [col for col in expected if col not in df.columns]
        if missing_cols:
            logger.error("Archivo %s rechazado. Faltan columnas: %s", path, missing_cols)
            return None

        return df[expected].copy()

    except Exception:
        logger.exception("Error al leer el archivo %s", path)
        return None


def get_raw_files(raw_dir: str | Path, extensions: set[str] | None = None) -> list[Path]:
    """
    Retorna una lista ordenada de archivos válidos en raw_dir,
    excluyendo ocultos y temporales de Office (~$).
    """
    allowed = extensions or {".csv", ".xlsx", ".xls"}
    base = Path(raw_dir)

    if not base.is_dir():
        logger.warning("El directorio raw no existe: %s", base)
        return []

    files = [
        p for p in base.iterdir()
        if p.is_file()
        and not p.name.startswith("~$")
        and not p.name.startswith(".")
        and p.suffix.lower() in allowed
    ]
    return sorted(files, key=lambda p: p.name.lower())
