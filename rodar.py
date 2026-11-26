"""Roda todas as consultas de sql/ e imprime o resultado.

Uso:  python gerar_banco.py && python rodar.py [filtro]
Ex.:  python rodar.py 05      (só a consulta de atrasos seguidos)
"""
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).parent


def executar(arquivo: Path, con: sqlite3.Connection):
    cur = con.execute(arquivo.read_text(encoding="utf-8"))
    return [d[0] for d in cur.description], cur.fetchall()


def main(filtro: str = "") -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = sqlite3.connect(RAIZ / "logistica.db")
    for arq in sorted((RAIZ / "sql").glob(f"*{filtro}*.sql")):
        colunas, linhas = executar(arq, con)
        print(f"\n== {arq.stem} ({len(linhas)} linhas)")
        larg = [max(len(str(c)), *(len(str(l[i])) for l in linhas[:10])) for i, c in enumerate(colunas)]
        print("  ".join(str(c).ljust(w) for c, w in zip(colunas, larg)))
        for l in linhas[:10]:
            print("  ".join(str(v).ljust(w) for v, w in zip(l, larg)))
        if len(linhas) > 10:
            print(f"... +{len(linhas) - 10}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
