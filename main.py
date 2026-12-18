import logging
import shutil
from datetime import datetime
from pathlib import Path
import pandas as pd

from config import settings
from src import extract, load, transform

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(settings.LOGS_DIR / "etl.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def _move_to_processed(file_path: Path, processed_dir: Path) -> Path:
    dest = processed_dir / file_path.name
    if dest.exists():
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = processed_dir / f"{file_path.stem}_{ts}{file_path.suffix}"
    shutil.move(str(file_path), str(dest))
    return dest


def _load_existing_master(master_path: Path) -> pd.DataFrame:
    if not master_path.exists():
        return pd.DataFrame()
    try:
        return pd.read_excel(master_path, engine="openpyxl")
    except Exception:
        logger.exception("No se pudo leer el maestro existente en %s; se usará solo el lote actual.", master_path)
        return pd.DataFrame()


def run_pipeline() -> None:
    logger.info("--- Iniciando Pipeline ETL ---")

    raw_files = extract.get_raw_files(settings.RAW_DIR)
    if not raw_files:
        logger.info("No hay archivos pendientes en la carpeta raw.")
        return

    valid_frames: list[pd.DataFrame] = []
    incident_frames: list[pd.DataFrame] = []
    files_processed_count = 0
    files_rejected_count = 0

    for file_path in raw_files:
        logger.info("Procesando archivo: %s", file_path.name)

        df_raw = extract.load_file(file_path)
        if df_raw is None:
            files_rejected_count += 1
            incident_frames.append(
                pd.DataFrame([{
                    "archivo_origen": file_path.name,
                    "error_detalle": "Archivo rechazado en extracción (esquema, duplicados o lectura)",
                }])
            )
            continue

        df_valid, df_incidents = transform.clean_row_by_row(df_raw, file_path.name)

        if not df_valid.empty:
            valid_frames.append(df_valid)
        if not df_incidents.empty:
            incident_frames.append(df_incidents)

        try:
            moved_to = _move_to_processed(file_path, settings.PROCESSED_DIR)
            logger.info("Archivo movido a processed: %s", moved_to.name)
            files_processed_count += 1
        except Exception:
            logger.exception("Error al mover archivo %s", file_path.name)

    all_valid_batch = pd.concat(valid_frames, ignore_index=True) if valid_frames else pd.DataFrame()
    all_incidents_batch = pd.concat(incident_frames, ignore_index=True) if incident_frames else pd.DataFrame()

    # 1. Guardar incidencias SIEMPRE que existan (aunque no haya filas válidas)
    if not all_incidents_batch.empty:
        load.save_incidents(all_incidents_batch)

    # 2. Consolidar maestro acumulado + lote actual y deduplicar
    master_path = settings.OUTPUT_DIR / settings.MASTER_REPORT_NAME
    existing_master = _load_existing_master(master_path)

    master_combined = pd.concat(
        [frame for frame in (existing_master, all_valid_batch) if not frame.empty],
        ignore_index=True,
    ) if (not existing_master.empty or not all_valid_batch.empty) else pd.DataFrame()

    if not master_combined.empty:
        # Clave de negocio recomendada si quieres evitar duplicados entre archivos:
        # subset=["fecha", "producto", "monto", "vendedor"]
        master_combined = transform.deduplicate_data(master_combined)
        load.save_master_report(master_combined)
    else:
        logger.warning("No hay registros válidos en el maestro ni en el lote actual.")

    # 3. Resumen ejecutivo siempre al final de la corrida
    load.generate_executive_summary(
        df_valid=master_combined,
        total_files=files_processed_count,
        total_incidents=len(all_incidents_batch),
    )

    logger.info(
        "Pipeline completado. Procesados: %d | Rechazados: %d | Incidencias lote: %d",
        files_processed_count,
        files_rejected_count,
        len(all_incidents_batch),
    )


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception:
        logger.critical("Falla crítica en el sistema", exc_info=True)
