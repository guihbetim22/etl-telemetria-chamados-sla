import os
import sqlite3
import pandas as pd
import numpy as np

RAW_PATH = "data/raw/chamados_itsm_raw.csv"
DB_PATH = "data/warehouse/telemetria_sla.db"

SLA_METAS_HORAS = {
    "P1 - Crítica": 4.0,
    "P2 - Alta": 8.0,
    "P3 - Média": 24.0,
    "P4 - Baixa": 48.0,
}

def extract(path: str) -> pd.DataFrame:
    print("[1/3] Extraindo dados brutos...")
    return pd.read_csv(path)

def transform(df: pd.DataFrame) -> dict:
    print("[2/3] Aplicando limpeza, regras de negócio e modelagem Star Schema...")
    
    df = df.drop_duplicates(subset=["ticket_id"]).copy()
    
    df["analista_responsavel"] = df["analista_responsavel"].fillna("Fila Não Atribuída").str.strip()
    mapa_sistemas = {
        "sap": "SAP",
        "totvs protheus": "TOTVS Protheus"
    }
    df["sistema"] = df["sistema"].str.strip().replace(mapa_sistemas)
    
    for col in ["data_abertura", "data_primeira_resposta", "data_fechamento"]:
        df[col] = pd.to_datetime(df[col], format="mixed", errors="coerce")
        
    df["tempo_resposta_min"] = (
        (df["data_primeira_resposta"] - df["data_abertura"]).dt.total_seconds() / 60
    ).round(2)
    
    df["mttr_horas"] = (
        (df["data_fechamento"] - df["data_abertura"]).dt.total_seconds() / 3600
    ).round(2)
    
    df["sla_meta_horas"] = df["prioridade"].map(SLA_METAS_HORAS)
    df["status_sla"] = np.where(
        df["status"] != "Fechado",
        "Em Aberto",
        np.where(df["mttr_horas"] <= df["sla_meta_horas"], "Dentro do SLA", "SLA Violado")
    )
    
    d_analistas = (
        df[["analista_responsavel"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    d_analistas["id_analista"] = d_analistas.index + 1
    
    d_sistemas = (
        df[["sistema"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    d_sistemas["id_sistema"] = d_sistemas.index + 1
    
    df["data_ref"] = df["data_abertura"].dt.date
    d_calendario = (
        df[["data_ref"]]
        .drop_duplicates()
        .sort_values("data_ref")
        .reset_index(drop=True)
    )
    d_calendario["id_data"] = d_calendario.index + 1
    dt_series = pd.to_datetime(d_calendario["data_ref"])
    d_calendario["ano"] = dt_series.dt.year
    d_calendario["mes"] = dt_series.dt.month
    d_calendario["dia_semana"] = dt_series.dt.day_name()
    
    f_chamados = (
        df.merge(d_analistas, on="analista_responsavel")
          .merge(d_sistemas, on="sistema")
          .merge(d_calendario[["data_ref", "id_data"]], on="data_ref")
    )
    
    colunas_fato = [
        "ticket_id", "id_data", "id_analista", "id_sistema",
        "prioridade", "canal_abertura", "status", "status_sla",
        "tempo_resposta_min", "mttr_horas", "sla_meta_horas", "reaberturas"
    ]
    f_chamados = f_chamados[colunas_fato]
    
    return {
        "dAnalistas": d_analistas[["id_analista", "analista_responsavel"]],
        "dSistemas": d_sistemas[["id_sistema", "sistema"]],
        "dCalendario": d_calendario[["id_data", "data_ref", "ano", "mes", "dia_semana"]],
        "fChamados": f_chamados
    }

def load(tabelas: dict, db_path: str):
    print(f"[3/3] Carregando tabelas no Data Warehouse ({db_path})...")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        for nome_tabela, dataframe in tabelas.items():
            dataframe.to_sql(nome_tabela, conn, if_exists="replace", index=False)
            print(f"  -> Tabela '{nome_tabela}' carregada com {len(dataframe)} linhas.")

if __name__ == "__main__":
    df_raw = extract(RAW_PATH)
    tabelas_gold = transform(df_raw)
    load(tabelas_gold, DB_PATH)
    print("Pipeline ETL concluído com sucesso!")
