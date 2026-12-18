import logging
import numpy as np
import pandas as pd

from config.settings import (
    DATE_FORMATS,
    DEFAULT_CURRENCY_SYMBOL,
    EXPECTED_COLUMNS,
    MIN_VALID_DATE,
)

logger = logging.getLogger(__name__)


def _parse_amount(raw_value) -> tuple[float | None, str | None]:
    if pd.isna(raw_value):
        return None, "Monto nulo o vacío"

    text = str(raw_value).strip()
    if not text:
        return None, "Monto nulo o vacío"

    cleaned = text.replace(DEFAULT_CURRENCY_SYMBOL, "").replace(" ", "")

    # Soporta formato US (1,250.50) y formato ES/LATAM (1.250,50)
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned and cleaned.count(",") == 1 and len(cleaned.split(",")[1]) <= 2:
        cleaned = cleaned.replace(",", ".")
    else:
        cleaned = cleaned.replace(",", "")

    try:
        val = float(cleaned)
    except (ValueError, TypeError):
        return None, f"Monto inválido: {raw_value}"

    if not np.isfinite(val):
        return None, f"Monto no finito: {raw_value}"

    return val, None


def _parse_date(raw_value) -> tuple[pd.Timestamp | None, str | None]:
    if pd.isna(raw_value):
        return None, "Fecha nula o vacía"

    text = str(raw_value).strip()
    if not text:
        return None, "Fecha nula o vacía"

    parsed = None
    for fmt in DATE_FORMATS:
        try:
            parsed = pd.to_datetime(text, format=fmt, errors="raise")
            break
        except (ValueError, TypeError):
            continue

    if parsed is None:
        parsed = pd.to_datetime(text, dayfirst=True, errors="coerce")

    if pd.isna(parsed):
        return None, f"Formato de fecha no reconocido: {raw_value}"

    min_date = pd.to_datetime(MIN_VALID_DATE)
    if parsed < min_date:
        return None, f"Fecha anterior al mínimo permitido ({MIN_VALID_DATE}): {raw_value}"

    return parsed, None


def clean_row_by_row(df: pd.DataFrame, file_origin: str):
    """
    Procesa el DataFrame fila por fila para separar registros válidos de incidencias.
    """
    valid_records = []
    incidents = []
    min_date = pd.to_datetime(MIN_VALID_DATE)

    for idx, row in df.iterrows():
        if row.isna().all():
            continue

        errors = []
        clean_data = {}

        # Producto
        prod_raw = row.get("producto")
        if pd.isna(prod_raw) or not str(prod_raw).strip():
            errors.append("Producto nulo o vacío")
        else:
            clean_data["producto"] = " ".join(str(prod_raw).strip().split())

        # Vendedor
        vend_raw = row.get("vendedor")
        if pd.isna(vend_raw) or not str(vend_raw).strip():
            errors.append("Vendedor nulo o vacío")
        else:
            clean_data["vendedor"] = " ".join(str(vend_raw).strip().split())

        # Monto
        monto_val, monto_err = _parse_amount(row.get("monto"))
        if monto_err:
            errors.append(monto_err)
        else:
            clean_data["monto"] = monto_val

        # Fecha
        fecha_val, fecha_err = _parse_date(row.get("fecha"))
        if fecha_err:
            errors.append(fecha_err)
        else:
            clean_data["fecha"] = fecha_val

        if errors:
            incident_entry = row.to_dict()
            incident_entry["fila_origen"] = idx
            incident_entry["error_detalle"] = "; ".join(errors)
            incident_entry["archivo_origen"] = file_origin
            incidents.append(incident_entry)
        else:
            clean_data["archivo_origen"] = file_origin
            valid_records.append(clean_data)

    valid_cols = [*EXPECTED_COLUMNS, "archivo_origen"]
    df_valid = (
        pd.DataFrame(valid_records, columns=valid_cols)
        if valid_records
        else pd.DataFrame(columns=valid_cols)
    )
    df_incidents = pd.DataFrame(incidents) if incidents else pd.DataFrame()
    return df_valid, df_incidents


def deduplicate_data(df: pd.DataFrame, subset: list[str] | None = None) -> pd.DataFrame:
    """
    Elimina duplicados exactos o por clave de negocio.
    """
    if df.empty:
        return df

    initial_count = len(df)
    df_clean = df.drop_duplicates(subset=subset) if subset else df.drop_duplicates()
    final_count = len(df_clean)
    if initial_count > final_count:
        logger.info("Se eliminaron %d registros duplicados.", initial_count - final_count)
    return df_clean