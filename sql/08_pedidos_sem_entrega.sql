-- Pergunta: quais pedidos nunca foram entregues, e há quanto tempo estão parados?
-- Anti-join com LEFT JOIN ... IS NULL (mesmo resultado de NOT EXISTS).
-- A "data de corte" é a última entrega registrada: assim o resultado não muda
-- dependendo do dia em que a consulta roda.
SELECT
    p.id                    AS pedido,
    c.nome                  AS cliente,
    c.uf,
    p.data_prometida,
    CAST(julianday((SELECT MAX(data_entrega) FROM entregas)) - julianday(p.data_prometida) AS INTEGER)
                            AS dias_apos_prometido
FROM pedidos p
JOIN clientes c       ON c.id = p.cliente_id
LEFT JOIN entregas e  ON e.pedido_id = p.id
WHERE e.pedido_id IS NULL
ORDER BY dias_apos_prometido DESC;
