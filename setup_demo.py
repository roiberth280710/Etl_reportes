from pathlib import Path
import pandas as pd

from config.settings import RAW_DIR


def generate_dirty_data(raw_dir: Path = RAW_DIR) -> None:
    raw_path = Path(raw_dir)
    raw_path.mkdir(parents=True, exist_ok=True)

    # 1. CSV sucio
    data_csv = {
        "fecha": ["2023-01-01", "02/01/2023", "2023-13-01", None, "2023-01-05"],
        "producto": ["Laptop ", " Mouse", "Monitor", "Teclado", "Laptop"],
        "monto": ["$1200.50", "25.00", "invalid_monto", "$150.00", "300.25"],
        "vendedor": ["Juan", "Ana", "Juan", "Luis", None],
    }
    df_csv = pd.DataFrame(data_csv)
    df_csv.loc[len(df_csv)] = [None, None, None, None]
    df_csv.to_csv(raw_path / "ventas_enero.csv", index=False)

    # 2. Excel sucio (mayúsculas + duplicado exacto)
    data_xlsx = {
        "FECHA": ["2023-02-01", "2023-02-02", "2023-02-03", "2023-02-04"],
        "PRODUCTO": ["Monitor", "Monitor", "Cargador", "Teclado"],
        "MONTO": [300.00, 300.00, 45.00, 15.00],
        "VENDEDOR": ["Ana", "Ana", "Pedro", "Ana"],
    }
    df_xlsx = pd.DataFrame(data_xlsx)
    df_xlsx = pd.concat([df_xlsx, df_xlsx.iloc[[0]]], ignore_index=True)
    df_xlsx.to_excel(raw_path / "ventas_febrero.xlsx", index=False, engine="openpyxl")

    print(f"Datos de prueba generados en {raw_path}")


if __name__ == "__main__":
    generate_dirty_data()