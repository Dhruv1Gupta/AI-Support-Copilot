"""Load the Excel knowledge base into MySQL (or SQLite).  Usage: python scripts/load_excel.py [file.xlsx]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from bot import config
from bot.db import DB

path = sys.argv[1] if len(sys.argv) > 1 else config.EXCEL_PATH
df = pd.read_excel(path, sheet_name="Knowledge_Base")
db = DB()
n = db.replace_kb(df)
print(f"Loaded {n} rows from {path} into {db.backend} database.")
