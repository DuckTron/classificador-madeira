import pandas as pd
import subprocess
import time
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

entrada = "data/silver/silver.csv"
saida_dir = "data/gold"
saida = f"{saida_dir}/gold_full.jsonl"

os.makedirs(saida_dir, exist_ok=True)

df = pd.read_csv(entrada)

processados_ids = set()

if os.path.exists(saida):
    with open(saida, "r", encoding="utf-8") as f:
        for linha in f:
            try:
                registro = json.loads(linha)
                processados_ids.add(registro.get("fk_id_sac"))
            except:
                pass

df = df[~df["fk_id_sac"].isin(processados_ids)]

total = len(df)
processados = 0

lock_write = Lock()
lock_progress = Lock()

modelo = "gemma3:27b"


def build_prompt(row):
    return f"""
Analise o caso abaixo e responda EXCLUSIVAMENTE no formato JSON especificado.

Objetivo: identificar se o caso é aderente ao motivo "Produto Quebrado".

Motivo alvo: Produto Quebrado

Submotivos válidos:
- Quebra
- Batida
- Riscado
- Amassado
- Lascado
- Rasgado
- Molhado
- Furado
- Empenado

Dados do SAC:
Motivo: {row.get("motivo_abertura_sac_cliente", "")}
Submotivo: {row.get("submotivo_sac_abertura_sac_cliente", "")}
Descrição: {row.get("descricao_sac", "")}

Formato obrigatório da resposta (JSON puro):
{{
  "aderente": true ou false,
  "classificacao": "um submotivo da lista ou outro texto curto"
}}
"""


def processar(row_dict):
    global processados
    inicio = time.time()
    prompt = build_prompt(row_dict)

    try:
        proc = subprocess.run(
            ["ollama", "run", modelo],
            input=prompt.encode("utf-8"),
            capture_output=True
        )
        resposta = proc.stdout.decode("utf-8", errors="replace").strip()
    except Exception as e:
        resposta = f"ERRO: {str(e)}"

    tempo = round(time.time() - inicio, 2)

    resultado = row_dict.copy()
    resultado["modelo"] = modelo
    resultado["tempo_segundos"] = tempo
    resultado["resposta_llm_raw"] = resposta

    with lock_write:
        with open(saida, "a", encoding="utf-8") as f:
            f.write(json.dumps(resultado, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())

    with lock_progress:
        processados += 1
        tempo_medio = (time.time() - inicio_global) / processados
        restantes = total - processados
        eta_segundos = int(restantes * tempo_medio)
        eta_horas = round(eta_segundos / 3600, 2)
        print(f"{processados}/{total} processados - ETA {eta_horas}h")


inicio_global = time.time()

with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(processar, row.to_dict())
               for _, row in df.iterrows()]
    for _ in as_completed(futures):
        pass

print("Finalizado.")
