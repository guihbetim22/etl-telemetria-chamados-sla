import os
import random
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

os.makedirs("data/raw", exist_ok=True)
random.seed(42)
np.random.seed(42)

N_REGISTROS = 3000

analistas = ["Guilherme Betim", "Lucas Ferreira", "Mariana Souza", "Pedro Almeida", "Carla Mendes", None]
sistemas = ["SAP", "TOTVS Protheus", "ERP Interno", "Portal Web", "Infraestrutura", "sap", "totvs protheus"]
prioridades = ["P1 - Crítica", "P2 - Alta", "P3 - Média", "P4 - Baixa"]
canais = ["Portal ITSM", "Telefone", "E-mail", "Chat N1"]

data_base = datetime(2026, 1, 1, 8, 0, 0)
registros = []

for i in range(1, N_REGISTROS + 1):
    abertura = data_base + timedelta(minutes=random.randint(0, 60 * 24 * 180))
    prioridade = random.choices(prioridades, weights=[0.10, 0.25, 0.45, 0.20])[0]
    
    if "P1" in prioridade:
        resp_min = random.randint(5, 90)
        resol_horas = round(random.uniform(0.5, 8.0), 2)
    elif "P2" in prioridade:
        resp_min = random.randint(15, 240)
        resol_horas = round(random.uniform(2.0, 16.0), 2)
    elif "P3" in prioridade:
        resp_min = random.randint(30, 480)
        resol_horas = round(random.uniform(4.0, 40.0), 2)
    else:
        resp_min = random.randint(60, 720)
        resol_horas = round(random.uniform(8.0, 72.0), 2)

    primeira_resp = abertura + timedelta(minutes=resp_min)
    fechamento = abertura + timedelta(hours=resol_horas)
    
    status = "Fechado" if random.random() > 0.04 else "Em Andamento"
    fechamento_str = fechamento.strftime("%Y-%m-%d %H:%M:%S") if status == "Fechado" else None
    if fechamento_str and random.random() < 0.05:
        fechamento_str = fechamento.strftime("%d/%m/%Y %H:%M")

    registros.append({
        "ticket_id": f"INC-{10000 + i}",
        "data_abertura": abertura.strftime("%Y-%m-%d %H:%M:%S"),
        "data_primeira_resposta": primeira_resp.strftime("%Y-%m-%d %H:%M:%S"),
        "data_fechamento": fechamento_str,
        "prioridade": prioridade,
        "sistema": random.choice(sistemas),
        "canal_abertura": random.choice(canais),
        "analista_responsavel": random.choice(analistas),
        "status": status,
        "reaberturas": random.choices([0, 1, 2], weights=[0.85, 0.12, 0.03])[0]
    })

df = pd.DataFrame(registros)
df = pd.concat([df, df.sample(15, random_state=42)], ignore_index=True)

df.to_csv("data/raw/chamados_itsm_raw.csv", index=False, encoding="utf-8")
print(f"Arquivo bruto gerado com {len(df)} registros em data/raw/chamados_itsm_raw.csv")
