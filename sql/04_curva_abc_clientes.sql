-- Pergunta: quais clientes concentram o volume (curva ABC)?
-- A = até 80% do peso acumulado, B = até 95%, C = o resto.
-- O % acumulado usa SUM() OVER com ORDER BY: soma corrida do maior para o menor.
WITH volume AS (
    SELECT c.id, c.nome, c.uf, SUM(p.peso_kg) AS peso_total
    FROM pedidos p
    JOIN clientes c ON c.id = p.cliente_id
    GROUP BY c.id
),
acumulado AS (
    SELECT *,
        100.0 * SUM(peso_total) OVER (ORDER BY peso_total DESC, id
                                      ROWS UNBOUNDED PRECEDING)
              / SUM(peso_total) OVER () AS pct_acumulado
    FROM volume
)
SELECT
    nome, uf,
    ROUND(peso_total / 1000, 1) AS toneladas,
    ROUND(pct_acumulado, 1)     AS pct_acumulado,
    CASE WHEN pct_acumulado - 100.0 * peso_total / SUM(peso_total) OVER () < 80 THEN 'A'
         WHEN pct_acumulado - 100.0 * peso_total / SUM(peso_total) OVER () < 95 THEN 'B'
         ELSE 'C' END            AS classe
FROM acumulado
ORDER BY peso_total DESC;
