import logging
from pathlib import Path
import pandas as pd

from config.settings import (
    DEFAULT_CURRENCY_SYMBOL,
    EXECUTIVE_SUMMARY_NAME,
    INCIDENTS_REPORT_NAME,
    MASTER_REPORT_NAME,
    OUTPUT_DIR,
)

logger = logging.getLogger(__name__)


def _write_atomic_bytes(target: Path, writer_fn) -> None:
    """Escribe a un archivo temporal en el mismo directorio y reemplaza atómicamente."""
    tmp_path = target.with_suffix(target.suffix + ".tmp")
    writer_fn(tmp_path)
    tmp_path.replace(target)


def save_master_report(df: pd.DataFrame, output_dir: Path = OUTPUT_DIR) -> bool:
    """Guarda el reporte maestro consolidado en Excel de forma atómica."""
    output_path = Path(output_dir) / MASTER_REPORT_NAME
    if df is None or df.empty:
        logger.warning("DataFrame válido vacío; no se sobrescribirá %s", output_path)
        return False

    try:
        _write_atomic_bytes(
            output_path,
            lambda p: df.to_excel(p, index=False, engine="openpyxl"),
        )
        logger.info("Reporte maestro guardado en: %s (%d filas)", output_path, len(df))
        return True
    except Exception:
        logger.exception("Error al guardar reporte maestro en %s", output_path)
        return False


def save_incidents(
    df_incidents: pd.DataFrame,
    output_dir: Path = OUTPUT_DIR,
    dedup_subset: list[str] | None = None,
) -> bool:
    """
    Guarda incidencias en CSV evitando duplicados exactos o por clave de lote.
    """
    if df_incidents is None or df_incidents.empty:
        return True

    output_path = Path(output_dir) / INCIDENTS_REPORT_NAME
    try:
        if output_path.exists():
            existing = pd.read_csv(output_path, dtype=str)
            incoming = df_incidents.astype(str)
            combined = pd.concat([existing, incoming], ignore_index=True)

            if dedup_subset:
                valid_cols = [c for c in dedup_subset if c in combined.columns]
                if valid_cols:
                    combined = combined.drop_duplicates(subset=valid_cols, keep="last")
            else:
                combined = combined.drop_duplicates(keep="last")

            _write_atomic_bytes(
                output_path,
                lambda p: combined.to_csv(p, index=False, encoding="utf-8-sig"),
            )
        else:
            _write_atomic_bytes(
                output_path,
                lambda p: df_incidents.to_csv(p, index=False, encoding="utf-8-sig"),
            )

        logger.info("Incidencias registradas en: %s", output_path)
        return True
    except Exception:
        logger.exception("Error al guardar incidencias en %s", output_path)
        return False


def generate_executive_summary(
    df_valid: pd.DataFrame,
    total_files: int,
    total_incidents: int,
    output_dir: Path = OUTPUT_DIR,
) -> bool:
    """Genera un resumen ejecutivo en texto plano de forma segura."""
    summary_path = Path(output_dir) / EXECUTIVE_SUMMARY_NAME

    has_valid = df_valid is not None and not df_valid.empty
    valid_count = len(df_valid) if has_valid else 0

    if has_valid and "monto" in df_valid.columns:
        montos = pd.to_numeric(df_valid["monto"], errors="coerce")
        total_sales = float(montos.fillna(0).sum())
    else:
        total_sales = 0.0

    top_product = "N/A"
    if has_valid and "producto" in df_valid.columns:
        modes = df_valid["producto"].dropna().astype(str).str.strip()
        modes = modes[modes != ""]
        if not modes.empty:
            top_product = modes.mode().iloc[0]

    summary_content = f"""
==================================================
      RESUMEN EJECUTIVO - PIPELINE ETL
==================================================
Fecha de ejecución: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}

MÉTRICAS CLAVE:
--------------------------------------------------
- Archivos procesados: {total_files}
- Registros válidos consolidados: {valid_count}
- Registros con incidencias (errores): {total_incidents}
- Monto total de ventas: {DEFAULT_CURRENCY_SYMBOL}{total_sales:,.2f}
- Producto más vendido: {top_product}

DETALLE TÉCNICO:
--------------------------------------------------
El reporte maestro ha sido generado en: {MASTER_REPORT_NAME}
Los registros fallidos se encuentran en: {INCIDENTS_REPORT_NAME}
Para más detalles técnicos, consulte el log en la carpeta /logs.
==================================================
""".lstrip()

    try:
        def _write_text(p: Path) -> None:
            p.write_text(summary_content, encoding="utf-8")

        _write_atomic_bytes(summary_path, _write_text)
        logger.info("Resumen ejecutivo generado en: %s", summary_path)
        return True
    except Exception:
        logger.exception("Error al generar resumen ejecutivo en %s", summary_path)
        return False
