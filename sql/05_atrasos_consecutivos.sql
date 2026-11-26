-- Pergunta: alguma transportadora teve 5 ou mais atrasos SEGUIDOS?
-- Um atraso isolado é ruído; uma sequência é sinal de problema (frota, motorista, rota).
-- Técnica "gaps and islands": a diferença entre dois ROW_NUMBER fica constante
-- enquanto a sequência de atrasos continua, e serve de identificador do grupo.
WITH ordenadas AS (
    SELECT
        e.transportadora_id,
        e.pedido_id,
        e.data_entrega,
        e.data_entrega > p.data_prometida AS atrasou,
        ROW_NUMBER() OVER (PARTITION BY e.transportadora_id ORDER BY e.data_entrega, e.pedido_id) AS n_geral
    FROM entregas e
    JOIN pedidos p ON p.id = e.pedido_id
),
grupos AS (
    SELECT *,
        n_geral - ROW_NUMBER() OVER (PARTITION BY transportadora_id, atrasou
                                     ORDER BY data_entrega, pedido_id) AS ilha
    FROM ordenadas
)
SELECT
    t.nome              AS transportadora,
    COUNT(*)            AS atrasos_seguidos,
    MIN(g.data_entrega) AS de,
    MAX(g.data_entrega) AS ate
FROM grupos g
JOIN transportadoras t ON t.id = g.transportadora_id
WHERE g.atrasou = 1
GROUP BY g.transportadora_id, g.ilha
HAVING COUNT(*) >= 5
ORDER BY atrasos_seguidos DESC, de;
