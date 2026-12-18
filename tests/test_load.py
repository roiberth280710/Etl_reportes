from pathlib import Path
import pandas as pd

from config import settings
from src import load


def test_save_incidents_is_idempotent(temp_dirs: dict[str, Path]) -> None:
    out = temp_dirs["output"]
    inc = pd.DataFrame(
        [
            {
                "archivo_origen": "e.csv",
                "fila_origen": 2,
                "error_detalle": "Monto inválido",
            }
        ]
    )

    assert load.save_incidents(inc, output_dir=out) is True
    assert load.save_incidents(inc, output_dir=out) is True

    saved = pd.read_csv(out / settings.INCIDENTS_REPORT_NAME)
    assert len(saved) == 1


def test_save_master_report_skips_empty(temp_dirs: dict[str, Path]) -> None:
    out = temp_dirs["output"]
    assert load.save_master_report(pd.DataFrame(), output_dir=out) is False
    assert not (out / settings.MASTER_REPORT_NAME).exists()


def test_executive_summary_handles_all_null_products(temp_dirs: dict[str, Path]) -> None:
    out = temp_dirs["output"]
    df = pd.DataFrame({"producto": [None, None], "monto": [10.0, 20.0]})

    assert load.generate_executive_summary(df, total_files=1, total_incidents=0, output_dir=out) is True
    text = (out / settings.EXECUTIVE_SUMMARY_NAME).read_text(encoding="utf-8")
    assert "Producto más vendido: N/A" in text