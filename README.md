# sql-logistica

Consultas SQL para perguntas comuns de logística, num banco SQLite com dados fictícios. Não precisa instalar nada além do Python.

```bash
python gerar_banco.py     # cria logistica.db
python rodar.py           # roda todas
python rodar.py 05        # só uma
```

Tabelas: `clientes`, `pedidos`, `entregas`, `transportadoras`, `faturas_frete`, `tabela_frete` (valor por kg por transportadora e UF). São 1.200 pedidos em 9 meses.

## Consultas

01. OTIF por transportadora, com "no prazo" e "completo" separados
02. Lead time por UF: média, mediana e P90 (sem `PERCENTILE_CONT`, que o SQLite não tem)
03. Custo real por kg × tabela combinada
04. Curva ABC de clientes por peso
05. Transportadoras com 5+ atrasos seguidos (gaps and islands)
06. Faturas de frete acima da tabela
07. Média móvel de 7 dias, com série de datas para dia sem pedido contar como zero
08. Pedidos sem entrega

Cada arquivo começa com a pergunta em comentário.

O gerador planta duas coisas para as consultas acharem: 7 atrasos seguidos de uma transportadora e 6 faturas cobradas 18% acima. Os testes (`pytest`) conferem isso e comparam o OTIF com um cálculo feito em Python.

Sobre a 05: comecei com corte em 3 atrasos seguidos, mas com uns 25% de entregas atrasadas isso acontece por acaso o tempo todo (saíam 17 linhas). Em 5 sobra só o que é padrão de verdade.
