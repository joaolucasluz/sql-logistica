-- Pergunta: qual transportadora entrega no prazo E completo (OTIF)?
-- OTIF = entregue até a data prometida com a quantidade total do pedido.
-- Mostro os dois componentes separados: um OTIF baixo por atraso pede conversa
-- diferente de um OTIF baixo por falta de item (aí o problema costuma ser o armazém).
SELECT
    t.nome                                                           AS transportadora,
    COUNT(*)                                                         AS entregas,
    ROUND(100.0 * AVG(e.data_entrega <= p.data_prometida), 1)        AS pct_no_prazo,
    ROUND(100.0 * AVG(e.qtd_entregue = p.qtd_itens), 1)              AS pct_completo,
    ROUND(100.0 * AVG(e.data_entrega <= p.data_prometida
                      AND e.qtd_entregue = p.qtd_itens), 1)          AS pct_otif
FROM entregas e
JOIN pedidos p         ON p.id = e.pedido_id
JOIN transportadoras t ON t.id = e.transportadora_id
GROUP BY t.nome
ORDER BY pct_otif DESC;
