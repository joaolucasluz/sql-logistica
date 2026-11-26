-- Pergunta: quanto tempo leva do pedido à entrega, por UF de destino?
-- Média engana quando há cauda longa; por isso mediana e P90.
-- SQLite não tem PERCENTILE_CONT, então calculo pela posição na fila ordenada.
WITH lead AS (
    SELECT
        c.uf,
        julianday(e.data_entrega) - julianday(p.data_pedido) AS dias,
        ROW_NUMBER() OVER (PARTITION BY c.uf
                           ORDER BY julianday(e.data_entrega) - julianday(p.data_pedido)) AS pos,
        COUNT(*)     OVER (PARTITION BY c.uf) AS n
    FROM entregas e
    JOIN pedidos  p ON p.id = e.pedido_id
    JOIN clientes c ON c.id = p.cliente_id
)
SELECT
    uf,
    MAX(n)                                              AS entregas,
    ROUND(AVG(dias), 1)                                 AS media_dias,
    MIN(CASE WHEN pos >= 0.5 * n THEN dias END)         AS mediana_dias,
    MIN(CASE WHEN pos >= 0.9 * n THEN dias END)         AS p90_dias
FROM lead
GROUP BY uf
ORDER BY p90_dias DESC;
