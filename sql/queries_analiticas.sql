-- 1. Taxa de cumprimento de SLA e MTTR médio por Sistema/ERP
SELECT 
    s.sistema,
    COUNT(f.ticket_id) AS total_chamados,
    ROUND(AVG(f.mttr_horas), 2) AS mttr_medio_horas,
    ROUND(
        100.0 * SUM(CASE WHEN f.status_sla = 'Dentro do SLA' THEN 1 ELSE 0 END) / 
        NULLIF(SUM(CASE WHEN f.status = 'Fechado' THEN 1 ELSE 0 END), 0), 
    2) AS taxa_sla_percentual
FROM fChamados f
JOIN dSistemas s ON f.id_sistema = s.id_sistema
GROUP BY s.sistema
ORDER BY total_chamados DESC;

-- 2. Ranking de Produtividade e Eficiência por Analista (CTE + Window Function)
WITH metricas_analista AS (
    SELECT 
        a.analista_responsavel,
        COUNT(f.ticket_id) AS chamados_atendidos,
        ROUND(AVG(f.mttr_horas), 2) AS mttr_medio,
        ROUND(
            100.0 * SUM(CASE WHEN f.status_sla = 'Dentro do SLA' THEN 1 ELSE 0 END) / COUNT(f.ticket_id),
        2) AS sla_cumprido_pct
    FROM fChamados f
    JOIN dAnalistas a ON f.id_analista = a.id_analista
    WHERE f.status = 'Fechado' AND a.analista_responsavel <> 'Fila Não Atribuída'
    GROUP BY a.analista_responsavel
)
SELECT 
    RANK() OVER (ORDER BY sla_cumprido_pct DESC, chamados_atendidos DESC) AS ranking_eficiencia,
    analista_responsavel,
    chamados_atendidos,
    mttr_medio,
    sla_cumprido_pct
FROM metricas_analista;
