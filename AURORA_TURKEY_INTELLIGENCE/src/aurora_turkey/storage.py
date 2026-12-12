from pathlib import Path
import sqlite3

def save_frame(df, table="turkey_indicators"):
    Path("data").mkdir(exist_ok=True)
    with sqlite3.connect("data/aurora_turkey.db") as con:
        df.to_sql(table, con, if_exists="append", index=False)
    return "data/aurora_turkey.db"
