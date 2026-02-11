import pandas as pd
from pathlib import Path

path = Path("data/gold/sql_runner_7gr88w8vprwy4p_2026-02-10_22-55-24.parquet")

df = pd.read_parquet(path, engine="pyarrow")

print(len(df))
