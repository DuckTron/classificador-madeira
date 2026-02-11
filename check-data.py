import pandas as pd

caminho = r"data\bronze\sql_runner_7gr88w8vprwy4p_2026-02-10_22-55-24.xlsx"

df = pd.read_excel(caminho)

print("Colunas e formatos:")
for coluna, tipo in df.dtypes.items():
    print(f"{coluna} -> {tipo}")

print("\nPrimeira linha:")
print(df.iloc[0])
