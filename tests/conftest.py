from pathlib import Path
import pytest

from config import settings


@pytest.fixture
def temp_dirs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    raw_dir = tmp_path / "raw"
    processed_dir = tmp_path / "processed"
    output_dir = tmp_path / "output"
    logs_dir = tmp_path / "logs"

    for d in (raw_dir, processed_dir, output_dir, logs_dir):
        d.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "RAW_DIR", raw_dir)
    monkeypatch.setattr(settings, "PROCESSED_DIR", processed_dir)
    monkeypatch.setattr(settings, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(settings, "LOGS_DIR", logs_dir)

    return {
        "raw": raw_dir,
        "processed": processed_dir,
        "output": output_dir,
        "logs": logs_dir,
    }