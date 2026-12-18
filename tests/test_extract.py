from pathlib import Path
import pandas as pd

from src import extract


def test_get_raw_files_ignores_temp_and_sorts(temp_dirs: dict[str, Path]) -> None:
    raw = temp_dirs["raw"]
    (raw / "b.csv").write_text("fecha,producto,monto,vendedor\n", encoding="utf-8")
    (raw / "~$lock.xlsx").write_text("lock", encoding="utf-8")
    (raw / ".hidden.csv").write_text("x", encoding="utf-8")
    (raw / "a.csv").write_text("fecha,producto,monto,vendedor\n", encoding="utf-8")

    files = extract.get_raw_files(raw)
    assert [f.name for f in files] == ["a.csv", "b.csv"]


def test_load_file_csv_semicolon_and_latin1(temp_dirs: dict[str, Path]) -> None:
    csv_path = temp_dirs["raw"] / "ventas_es.csv"
    content = "FECHA;PRODUCTO;MONTO;VENDEDOR\n2023-01-10;Cámara;$150.00;José\n"
    csv_path.write_bytes(content.encode("latin-1"))

    df = extract.load_file(csv_path)
    assert df is not None
    assert list(df.columns) == ["fecha", "producto", "monto", "vendedor"]
    assert len(df) == 1
    assert df.loc[0, "vendedor"] == "José"


def test_load_file_rejects_missing_columns(temp_dirs: dict[str, Path]) -> None:
    csv_path = temp_dirs["raw"] / "incompleto.csv"
    pd.DataFrame({"fecha": ["2023-01-01"], "monto": [10]}).to_csv(csv_path, index=False)

    assert extract.load_file(csv_path) is None