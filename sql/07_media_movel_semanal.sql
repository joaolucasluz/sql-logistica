-- Pergunta: o volume diário está subindo ou caindo?
-- Média móvel de 7 dias suaviza o efeito do dia da semana.
-- Uso uma série de datas (CTE recursiva) para que dia sem pedido conte como zero,
-- e não suma da média (erro comum que infla a média móvel).
WITH RECURSIVE dias(d) AS (
    SELECT MIN(data_pedido) FROM pedidos
    UNION ALL
    SELECT date(d, '+1 day') FROM dias WHERE d < (SELECT MAX(data_pedido) FROM pedidos)
),
diario AS (
    SELECT dias.d AS dia,
           COALESCE(SUM(p.peso_kg), 0) AS peso_kg
    FROM dias
    LEFT JOIN pedidos p ON p.data_pedido = dias.d
    GROUP BY dias.d
)
SELECT
    dia,
    ROUND(peso_kg, 0) AS peso_kg,
    ROUND(AVG(peso_kg) OVER (ORDER BY dia ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 0) AS media_movel_7d
FROM diario
ORDER BY dia;
