"""gera os gráficos comparativos a partir do resultado do benchmark"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PASTA = Path(__file__).resolve().parent / "assets"
ARQUIVO = PASTA / "resultados_benchmark.json"
CORES = {"BFS": "#2471a3", "DFS": "#c0392b"}
MARCADORES = {"BFS": "o", "DFS": "s"}


def main():
    dados = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    bairros = dados["bairros"]
    tamanhos = [bairro["vertices"] for bairro in bairros]
    rotulos = ["base real" if b["nome"] == "base_real" else f"{b['linhas']}×{b['colunas']}" for b in bairros]

    figura, eixos = plt.subplots(2, 2, figsize=(12, 8))
    metricas = [
        ("quarteiroes_medios", "Quarteirões médios por rota", False),
        ("tempo_rota_min_medio", "Tempo médio das rotas (min)", False),
        ("esquinas_visitadas_medias", "Esquinas visitadas por busca", False),
        ("tempo_execucao_ms", "Tempo para processar 200 pedidos (ms)", True),
    ]

    for eixo, (campo, titulo, escala_log) in zip(eixos.flat, metricas):
        for algoritmo in ("BFS", "DFS"):
            eixo.plot(
                tamanhos,
                [b["algoritmos"][algoritmo][campo] for b in bairros],
                color=CORES[algoritmo],
                marker=MARCADORES[algoritmo],
                label=algoritmo,
            )
        eixo.set_title(titulo)
        eixo.set_xlabel("esquinas do bairro")
        eixo.set_xticks(tamanhos, rotulos)
        if escala_log:
            eixo.set_yscale("log")
        eixo.grid(alpha=0.3)
        eixo.legend()

    figura.suptitle("BFS × DFS: bairro real e bairros simulados", fontsize=14)
    figura.tight_layout()
    destino = PASTA / "bfs_vs_dfs.png"
    figura.savefig(destino, dpi=140)
    plt.close(figura)
    print(f"Gráfico salvo em {destino}")


if __name__ == "__main__":
    main()
