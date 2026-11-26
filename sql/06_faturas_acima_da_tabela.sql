-- Pergunta: quais faturas de frete foram cobradas acima do combinado?
-- Auditoria linha a linha: valor esperado = peso x tabela da rota.
-- Tolerância de 1% para arredondamento; acima disso vira item para contestar.
SELECT
    f.id                                         AS fatura,
    f.pedido_id,
    t.nome                                       AS transportadora,
    c.uf,
    p.peso_kg,
    ROUND(p.peso_kg * tf.valor_por_kg, 2)        AS valor_tabela,
    f.valor_cobrado,
    ROUND(f.valor_cobrado - p.peso_kg * tf.valor_por_kg, 2)          AS diferenca,
    ROUND(100.0 * (f.valor_cobrado / (p.peso_kg * tf.valor_por_kg) - 1), 1) AS pct_acima
FROM faturas_frete f
JOIN entregas e        ON e.pedido_id = f.pedido_id
JOIN pedidos p         ON p.id = e.pedido_id
JOIN clientes c        ON c.id = p.cliente_id
JOIN transportadoras t ON t.id = e.transportadora_id
JOIN tabela_frete tf   ON tf.transportadora_id = e.transportadora_id AND tf.uf_destino = c.uf
WHERE f.valor_cobrado > p.peso_kg * tf.valor_por_kg * 1.01
ORDER BY diferenca DESC;
