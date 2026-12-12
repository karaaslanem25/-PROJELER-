import sqlite3
from pathlib import Path
import pandas as pd

def save_dataframe(df, database_path, table_name="orders"):
    """Persist the cleaned dataset in a local SQLite database."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        df.to_sql(table_name, connection, if_exists="replace", index=False)

def read_dataframe(database_path, table_name="orders"):
    """Read a stored table from SQLite."""
    with sqlite3.connect(database_path) as connection:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", connection)
