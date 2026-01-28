from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = [
    "Pedido",
    "Data",
    "Supervisor",
    "Região",
    "Valor Venda",
    "Lucro Liquido",
    "Email_Supervisor",
]


def load_sales_data(xlsx_path: Path) -> pd.DataFrame:
    df = pd.read_excel(xlsx_path, engine="openpyxl")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Colunas ausentes na planilha: {missing}")

    df = df.dropna(subset=["Email_Supervisor"])
    df["Email_Supervisor"] = df["Email_Supervisor"].astype(str).str.strip()

    return df
