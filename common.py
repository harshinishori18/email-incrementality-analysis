import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent
DB = ROOT / "data" / "campaign.db"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
CONTROL = "No E-Mail"
ARMS = ["Mens E-Mail", "Womens E-Mail"]

def load():
    with sqlite3.connect(DB) as con:
        return pd.read_sql("SELECT * FROM customers", con)

def run_sql(name):
    with sqlite3.connect(DB) as con:
        return pd.read_sql((ROOT / "sql" / name).read_text(), con)
