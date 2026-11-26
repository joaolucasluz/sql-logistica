"""Cria logistica.db (SQLite) com dados FICTÍCIOS de pedidos, entregas e faturas de frete.

Duas anomalias são plantadas de propósito, para as consultas terem o que achar:
  - a transportadora "Rota Sul" tem uma sequência de 7 entregas atrasadas seguidas;
  - 6 faturas foram cobradas acima da tabela de frete combinada.

Uso:  python gerar_banco.py [--seed 42]
"""
from __future__ import annotations

import argparse
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

BANCO = Path(__file__).parent / "logistica.db"

SCHEMA = """
CREATE TABLE transportadoras (id INTEGER PRIMARY KEY, nome TEXT NOT NULL UNIQUE);
CREATE TABLE clientes (id INTEGER PRIMARY KEY, nome TEXT NOT NULL, uf TEXT NOT NULL);
CREATE TABLE tabela_frete (
    transportadora_id INTEGER NOT NULL REFERENCES transportadoras(id),
    uf_destino TEXT NOT NULL,
    valor_por_kg REAL NOT NULL,
    PRIMARY KEY (transportadora_id, uf_destino)
);
CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),
    data_pedido TEXT NOT NULL,
    data_prometida TEXT NOT NULL,
    peso_kg REAL NOT NULL,
    qtd_itens INTEGER NOT NULL
);
CREATE TABLE entregas (
    pedido_id INTEGER PRIMARY KEY REFERENCES pedidos(id),
    transportadora_id INTEGER NOT NULL REFERENCES transportadoras(id),
    data_entrega TEXT NOT NULL,
    qtd_entregue INTEGER NOT NULL
);
CREATE TABLE faturas_frete (
    id INTEGER PRIMARY KEY,
    pedido_id INTEGER NOT NULL UNIQUE REFERENCES entregas(pedido_id),
    valor_cobrado REAL NOT NULL
);
"""

TRANSPORTADORAS = ["Rota Sul", "Expresso Campos", "TransVale Cargas", "Litoral Log"]
UFS = ["PR", "SC", "RS", "SP", "MS"]


def gerar(seed: int = 42, banco: Path = BANCO) -> None:
    rnd = random.Random(seed)
    banco.unlink(missing_ok=True)
    con = sqlite3.connect(banco)
    con.executescript(SCHEMA)

    con.executemany("INSERT INTO transportadoras VALUES (?, ?)", list(enumerate(TRANSPORTADORAS, 1)))
    clientes = [(i, f"Cliente {i:03d}", rnd.choice(UFS)) for i in range(1, 61)]
    con.executemany("INSERT INTO clientes VALUES (?, ?, ?)", clientes)
    tabela = {(t, uf): round(rnd.uniform(0.18, 0.45), 3) for t in range(1, 5) for uf in UFS}
    con.executemany("INSERT INTO tabela_frete VALUES (?, ?, ?)", [(t, uf, v) for (t, uf), v in tabela.items()])

    # Peso de compra concentrado em poucos clientes (curva ABC realista).
    pesos_cliente = [1 / (i ** 0.9) for i in range(1, 61)]
    inicio = date(2026, 1, 5)
    pedidos, entregas, faturas = [], [], []
    for pid in range(1, 1201):
        cli = rnd.choices(clientes, weights=pesos_cliente)[0]
        d_ped = inicio + timedelta(days=rnd.randint(0, 270))
        d_prom = d_ped + timedelta(days=rnd.randint(2, 6))
        peso = round(rnd.uniform(80, 4000), 1)
        itens = rnd.randint(1, 40)
        pedidos.append((pid, cli[0], d_ped.isoformat(), d_prom.isoformat(), peso, itens))

        if rnd.random() < 0.03:  # 3% ainda sem entrega
            continue
        transp = rnd.randint(1, 4)
        atraso = rnd.choices([-1, 0, 1, 2, 4], weights=[25, 50, 13, 8, 4])[0]
        d_ent = d_prom + timedelta(days=atraso)
        entregue = itens if rnd.random() > 0.06 else itens - rnd.randint(1, min(3, itens))
        entregas.append([pid, transp, d_ent.isoformat(), entregue])
        faturas.append([pid, pid, round(peso * tabela[(transp, cli[2])], 2)])

    # Anomalia 1: 7 atrasos seguidos da Rota Sul (id 1) nas últimas entregas dela.
    da_rota_sul = sorted((e for e in entregas if e[1] == 1), key=lambda e: e[2])[-7:]
    prometida = {p[0]: date.fromisoformat(p[3]) for p in pedidos}
    for e in da_rota_sul:
        e[2] = (prometida[e[0]] + timedelta(days=3)).isoformat()

    # Anomalia 2: 6 faturas cobradas 18% acima da tabela.
    for f in rnd.sample(faturas, 6):
        f[2] = round(f[2] * 1.18, 2)

    con.executemany("INSERT INTO pedidos VALUES (?, ?, ?, ?, ?, ?)", pedidos)
    con.executemany("INSERT INTO entregas VALUES (?, ?, ?, ?)", entregas)
    con.executemany("INSERT INTO faturas_frete VALUES (?, ?, ?)", faturas)
    con.commit()
    con.close()
    print(f"{banco.name}: {len(pedidos)} pedidos, {len(entregas)} entregas, {len(faturas)} faturas")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    gerar(ap.parse_args().seed)
