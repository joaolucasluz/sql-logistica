"""Cada consulta é conferida contra um cálculo independente em Python
ou contra a anomalia que o gerador plantou."""
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import gerar_banco  # noqa: E402
from rodar import executar  # noqa: E402


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    banco = tmp_path_factory.mktemp("db") / "logistica.db"
    gerar_banco.gerar(seed=42, banco=banco)
    c = sqlite3.connect(banco)
    yield c
    c.close()


def rodar(con, nome):
    colunas, linhas = executar(next((RAIZ / "sql").glob(f"{nome}*.sql")), con)
    return [dict(zip(colunas, l)) for l in linhas]


def test_todas_as_consultas_rodam(con):
    for arq in (RAIZ / "sql").glob("*.sql"):
        executar(arq, con)


def test_otif_confere_com_python(con):
    linhas = con.execute("""SELECT t.nome, e.data_entrega <= p.data_prometida, e.qtd_entregue = p.qtd_itens
                            FROM entregas e JOIN pedidos p ON p.id = e.pedido_id
                            JOIN transportadoras t ON t.id = e.transportadora_id""").fetchall()
    otif = defaultdict(list)
    for nome, prazo, completo in linhas:
        otif[nome].append(prazo and completo)
    esperado = {n: round(100 * sum(v) / len(v), 1) for n, v in otif.items()}
    assert {r["transportadora"]: r["pct_otif"] for r in rodar(con, "01")} == esperado


def test_curva_abc_fecha_100_e_comeca_em_A(con):
    r = rodar(con, "04")
    assert r[0]["classe"] == "A"
    assert r[-1]["pct_acumulado"] == pytest.approx(100.0)
    assert [x["classe"] for x in r] == sorted(x["classe"] for x in r)


def test_atrasos_seguidos_acha_a_sequencia_plantada(con):
    r = rodar(con, "05")
    assert any(x["transportadora"] == "Rota Sul" and x["atrasos_seguidos"] >= 7 for x in r)


def test_faturas_acima_acha_exatamente_as_6_plantadas(con):
    r = rodar(con, "06")
    assert len(r) == 6
    assert all(x["pct_acima"] == pytest.approx(18, abs=0.2) for x in r)


def test_media_movel_nao_pula_dias(con):
    r = rodar(con, "07")
    from datetime import date
    dias = [date.fromisoformat(x["dia"]) for x in r]
    assert all((b - a).days == 1 for a, b in zip(dias, dias[1:]))


def test_pedidos_sem_entrega_batem_com_contagem(con):
    sem = con.execute("SELECT COUNT(*) FROM pedidos WHERE id NOT IN (SELECT pedido_id FROM entregas)").fetchone()[0]
    assert len(rodar(con, "08")) == sem > 0
