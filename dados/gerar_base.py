"""Gera a base de dados simulada do bairro (dados/esquinas.csv, ruas.csv, pedidos.csv).

Uso:  python dados/gerar_base.py

A base é determinística (seed 42): rodar de novo gera exatamente os mesmos arquivos.
As regras da simulação estão em src/bairro.py.
"""
import csv
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent))

from src.bairro import gerar_bairro, gerar_pedidos  # noqa: E402


def salvar(nome, linhas, campos):
    with open(PASTA / nome, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def main():
    esquinas, ruas = gerar_bairro()
    pedidos = gerar_pedidos(esquinas)
    assert len({e["id"] for e in esquinas}) == len(esquinas), "esquina repetida"
    salvar("esquinas.csv", esquinas, ["id", "linha", "coluna", "nome"])
    salvar("ruas.csv", ruas, ["origem", "destino", "tempo_min", "via", "tipo", "mao", "situacao"])
    salvar("pedidos.csv", pedidos, ["id", "horario", "loja", "origem", "destino"])
    unicas = sum(r["mao"] == "unica" for r in ruas)
    obras = sum(r["situacao"] == "obra" for r in ruas)
    print(f"{len(esquinas)} esquinas, {len(ruas)} quarteirões "
          f"({unicas} de mão única, {obras} em obra), {len(pedidos)} pedidos")


if __name__ == "__main__":
    main()
