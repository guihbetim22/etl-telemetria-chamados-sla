# ⚙️ Pipeline ETL — Telemetria de Chamados e Indicadores de SLA

Pipeline de Engenharia de Dados desenvolvido em **Python** e **SQL** para extração, saneamento e modelagem dimensional de logs de atendimento técnico (ITSM), calculando métricas operacionais como **MTTR** (*Mean Time to Repair*), tempo de primeira resposta e cumprimento de **SLA** por criticidade.

---

### 🏗️ Arquitetura do Pipeline (Medallion)

```text
[Logs Brutos CSV] ──► [Camada Silver: Python/Pandas] ──► [Camada Gold: SQL Star Schema]
  (data/raw/)            • Deduplicação de tickets          • fChamados (Tabela Fato)
                         • Padronização de ERPs/Nulos       • dAnalistas, dSistemas, dCalendario
                         • Cálculo de MTTR e SLA            • Queries analíticas (CTEs & Window Functions)
```

---

### 📊 Regras de Negócio Aplicadas
* **Saneamento de Dados:** Remoção de registros duplicados, tratamento de filas sem atribuição, padronização de nomes de sistemas (`SAP`, `TOTVS Protheus`, etc.) e parsing de timestamps heterogêneos.
* **Cálculo de SLA por Criticidade:**
  * **P1 - Crítica:** Meta de até 4 horas
  * **P2 - Alta:** Meta de até 8 horas
  * **P3 - Média:** Meta de até 24 horas
  * **P4 - Baixa:** Meta de até 48 horas

---

### 🚀 Como Executar Localmente

```bash
# 1. Instale as dependências
pip install -r requirements.txt

# 2. Gere a base bruta simulada (Camada Bronze)
python src/gerar_dados.py

# 3. Execute o pipeline ETL e popule o Data Warehouse (Camada Gold)
python src/etl_pipeline.py
```

Após a execução, o banco relacional estará disponível em `data/warehouse/telemetria_sla.db` pronto para consultas via SQL ou conexão direta no **Power BI**.
