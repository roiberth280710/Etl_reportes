import pandas as pd

from src import transform


def test_clean_row_by_row_separates_valid_and_incidents() -> None:
    df = pd.DataFrame(
        {
            "fecha": ["2023-01-01", "02/01/2023", "2023-13-01", None, None],
            "producto": ["Laptop ", " Mouse", "Monitor", "Teclado", None],
            "monto": ["$1,200.50", "1.250,50", "invalid", "$50.00", None],
            "vendedor": ["Juan", "Ana", "Luis", "Pedro", None],
        }
    )

    valid, incidents = transform.clean_row_by_row(df, "ventas_test.csv")

    assert len(valid) == 2
    assert valid.loc[0, "monto"] == 1200.50
    assert valid.loc[1, "monto"] == 1250.50
    assert len(incidents) == 2
    assert set(incidents["archivo_origen"]) == {"ventas_test.csv"}


def test_deduplicate_data_removes_exact_duplicates() -> None:
    df = pd.DataFrame(
        {
            "fecha": ["2023-02-01", "2023-02-01"],
            "producto": ["Monitor", "Monitor"],
            "monto": [300.0, 300.0],
            "vendedor": ["Ana", "Ana"],
            "archivo_origen": ["feb.xlsx", "feb.xlsx"],
        }
    )

    deduped = transform.deduplicate_data(df)
    assert len(deduped) == 1