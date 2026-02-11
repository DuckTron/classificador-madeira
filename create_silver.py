import pandas as pd
from pathlib import Path

entrada = Path(
    "data/bronze/sql_runner_7gr88w8vprwy4p_2026-02-10_22-55-24.xlsx")
saida_dir = Path("data/silver")
saida_dir.mkdir(parents=True, exist_ok=True)
saida = saida_dir / "silver.csv"

colunas = [
    "sac_descricao",
    "fk_id_sac",
    "fk_id_item",
    "id_pedido",
    "pedido_pai",
    "id_pedido_letra",
    "produto",
    "sku_tratado",
    "categoria_nova_estrutura",
    "motivo_abertura_sac_cliente",
    "submotivo_sac_abertura_sac_cliente",
    "descricao_sac",
]

df = pd.read_excel(entrada, usecols=colunas)

df.to_csv(saida, index=False)

print(f"Total de linhas: {len(df)}")
