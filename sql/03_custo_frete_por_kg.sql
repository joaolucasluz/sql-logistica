-- Pergunta: quanto custa levar 1 kg para cada UF, por transportadora?
-- Custo pago (fatura) dividido pelo peso real, comparado com a tabela combinada.
SELECT
    c.uf,
    t.nome                                                AS transportadora,
    COUNT(*)                                              AS entregas,
    ROUND(SUM(f.valor_cobrado) / SUM(p.peso_kg), 3)       AS custo_real_kg,
    tf.valor_por_kg                                       AS tabela_kg,
    ROUND(100.0 * (SUM(f.valor_cobrado) / SUM(p.peso_kg) / tf.valor_por_kg - 1), 1) AS pct_acima_tabela
FROM faturas_frete f
JOIN entregas e        ON e.pedido_id = f.pedido_id
JOIN pedidos p         ON p.id = e.pedido_id
JOIN clientes c        ON c.id = p.cliente_id
JOIN transportadoras t ON t.id = e.transportadora_id
JOIN tabela_frete tf   ON tf.transportadora_id = e.transportadora_id AND tf.uf_destino = c.uf
GROUP BY c.uf, t.nome
ORDER BY c.uf, custo_real_kg;
