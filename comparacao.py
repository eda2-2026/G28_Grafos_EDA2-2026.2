"""benchmark BFS x DFS 
compara a BFS com a DFS em bairros de tamanhos diferentes
roda com: python comparacao.py
          python comparacao.py 20 30 40   # alturas; largura segue proporção 4:3
"""

import json
import platform
import random
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

from src.bairro import SEED, carregar_bairro, carregar_pedidos, gerar_bairro, montar_grafo
from src.bfs import busca_em_largura
from src.buscas import dfs

REPETICOES = 5
PARES_POR_BAIRRO = 200
ARQUIVO_SAIDA = Path(__file__).resolve().parent / "assets" / "resultados_benchmark.json"


def pares_da_base_real(grafo):
    """pedidos reais: cada consulta usa loja e cliente como par de busca"""
    return [(p["origem"], p["destino"]) for p in carregar_pedidos()]


def pares_sinteticos(grafo, linhas, colunas):
    vertices = grafo.vertices()
    rng = random.Random(SEED + linhas * 1000 + colunas)
    pares = []
    while len(pares) < PARES_POR_BAIRRO:
        origem, destino = rng.sample(vertices, 2)
        pares.append((origem, destino))
    return pares


def medir(algoritmo, grafo, pares):
    """mede uma rodada e retorna estatísticas de qualidade e tempo"""
    inicio = time.perf_counter()
    rotas = [algoritmo(grafo, origem, destino) for origem, destino in pares]
    duracao_ms = (time.perf_counter() - inicio) * 1000

    encontradas = [rota for rota in rotas if rota.encontrou]
    return {
        "tempo_execucao_ms": duracao_ms,
        "rotas_encontradas": len(encontradas),
        "taxa_sucesso_pct": 100 * len(encontradas) / len(pares) if pares else 0,
        "quarteiroes_medios": (
            statistics.mean(rota.quarteiroes for rota in encontradas) if encontradas else 0
        ),
        "tempo_rota_min_medio": (
            statistics.mean(rota.tempo_min for rota in encontradas) if encontradas else 0
        ),
        "esquinas_visitadas_medias": statistics.mean(rota.visitados for rota in rotas) if rotas else 0,
    }


def medir_com_repeticoes(algoritmo, grafo, pares):
    # a rodada de aquecimento evita medir a primeira inicialização de módulos
    medir(algoritmo, grafo, pares)
    rodadas = [medir(algoritmo, grafo, pares) for _ in range(REPETICOES)]
    resultado = dict(rodadas[0])
    resultado["tempo_execucao_ms"] = round(
        statistics.median(r["tempo_execucao_ms"] for r in rodadas), 3
    )
    for campo in (
        "taxa_sucesso_pct",
        "quarteiroes_medios",
        "tempo_rota_min_medio",
        "esquinas_visitadas_medias",
    ):
        resultado[campo] = round(resultado[campo], 3)
    return resultado


def configuracoes(tamanhos_extra=None):
    grafo_real = carregar_bairro()
    configuracoes_bairro = [{
        "nome": "base_real",
        "linhas": 15,
        "colunas": 20,
        "grafo": grafo_real,
        "pares": pares_da_base_real(grafo_real),
    }]

    tamanhos = tamanhos_extra or [30, 45, 60]
    for lado in tamanhos:
        # proporção 3:4; o gerador preserva a mesma regra de avenidas e ruas
        linhas, colunas = lado, round(lado * 4 / 3)
        esquinas, ruas = gerar_bairro(linhas=linhas, colunas=colunas, seed=SEED)
        grafo = montar_grafo(esquinas, ruas)
        configuracoes_bairro.append({
            "nome": "simulado",
            "linhas": linhas,
            "colunas": colunas,
            "grafo": grafo,
            "pares": pares_sinteticos(grafo, linhas, colunas),
        })
    return configuracoes_bairro


def main():
    tamanhos = [int(valor) for valor in sys.argv[1:]] or None
    algoritmos = {
        "BFS": busca_em_largura,
        "DFS": dfs,
    }
    resultados = {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "maquina": f"{platform.system()} {platform.machine()}",
        "seed": SEED,
        "repeticoes_medianas": REPETICOES,
        "dfs": "src.buscas.dfs (DFS iterativa compartilhada do Enzo)",
        "bairros": [],
    }

    for cenario in configuracoes(tamanhos):
        grafo, pares = cenario["grafo"], cenario["pares"]
        linha = {
            "nome": cenario["nome"],
            "linhas": cenario["linhas"],
            "colunas": cenario["colunas"],
            "vertices": len(grafo),
            "arestas_dirigidas": grafo.num_arestas(),
            "pares_consultados": len(pares),
            "algoritmos": {},
        }
        for nome, algoritmo in algoritmos.items():
            m = medir_com_repeticoes(algoritmo, grafo, pares)
            linha["algoritmos"][nome] = m
            imprimir(linha, nome, m)
        resultados["bairros"].append(linha)

    ARQUIVO_SAIDA.parent.mkdir(exist_ok=True)
    ARQUIVO_SAIDA.write_text(
        json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\nResultados salvos em {ARQUIVO_SAIDA}")


def imprimir(bairro, nome, medida):
    print(
        f"{bairro['nome']:<10} {bairro['vertices']:>5} vértices | {nome:<3} | "
        f"rotas {medida['rotas_encontradas']:>3}/{bairro['pares_consultados']} "
        f"({medida['taxa_sucesso_pct']:>5.1f}%) | "
        f"{medida['quarteiroes_medios']:>6.2f} quarteirões | "
        f"{medida['tempo_rota_min_medio']:>6.2f} min | "
        f"{medida['esquinas_visitadas_medias']:>7.1f} visitadas | "
        f"{medida['tempo_execucao_ms']:>8.3f} ms"
    )


if __name__ == "__main__":
    main()
