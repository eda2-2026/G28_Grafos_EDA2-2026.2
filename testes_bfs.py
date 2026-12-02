"""testes de BFS e ordenação de paradas de entrega"""

from src.bairro import carregar_bairro, carregar_pedidos
from src.bfs import busca_em_largura
from src.entregas import grafo_dependencias_entregas, ordenar_paradas_da_rodada
from src.grafo import Grafo
from src.ordenacao_topologica import CicloNoGrafoError, ordenacao_topologica


def teste_bfs_minimiza_quarteiroes_e_nao_minutos():
    grafo = Grafo()
    grafo.adicionar_aresta("loja", "avenida", peso=4)
    grafo.adicionar_aresta("avenida", "cliente", peso=1)
    grafo.adicionar_aresta("loja", "rua1", peso=1)
    grafo.adicionar_aresta("rua1", "rua2", peso=1)
    grafo.adicionar_aresta("rua2", "cliente", peso=1)

    rota = busca_em_largura(grafo, "loja", "cliente")
    assert rota.caminho == ["loja", "avenida", "cliente"]
    assert rota.quarteiroes == 2
    assert rota.tempo_min == 5  # caminho alternativo tem 3 arestas e só 3 minutos


def teste_bfs_respeita_sentido_das_ruas():
    grafo = Grafo()
    grafo.adicionar_aresta("A", "B", peso=2)
    ida = busca_em_largura(grafo, "A", "B")
    volta = busca_em_largura(grafo, "B", "A")
    assert ida.caminho == ["A", "B"]
    assert volta.caminho == [] and not volta.encontrou


def teste_bfs_origem_igual_destino():
    grafo = Grafo()
    grafo.adicionar_vertice("loja")
    rota = busca_em_largura(grafo, "loja", "loja")
    assert rota.caminho == ["loja"]
    assert rota.quarteiroes == 0 and rota.tempo_min == 0


def teste_bfs_rejeita_esquinas_desconhecidas():
    grafo = Grafo()
    grafo.adicionar_vertice("loja")
    try:
        busca_em_largura(grafo, "fantasma", "loja")
    except ValueError:
        pass
    else:
        raise AssertionError("a busca devia rejeitar uma origem fora do bairro")


def teste_bfs_na_base_real():
    grafo = carregar_bairro()
    pedido = carregar_pedidos()[0]
    rota = busca_em_largura(grafo, pedido["origem"], pedido["destino"])
    assert rota.encontrou
    assert rota.caminho[0] == pedido["origem"]
    assert rota.caminho[-1] == pedido["destino"]
    assert rota.quarteiroes == len(rota.caminho) - 1


def teste_topologica_respeita_coletas_e_entregas():
    pedidos = [
        {"id": "1", "loja": "Farmácia", "destino": "01-01"},
        {"id": "2", "loja": "Farmácia", "destino": "02-02"},
        {"id": "3", "loja": "Pizzaria", "destino": "03-03"},
    ]
    grafo = grafo_dependencias_entregas(pedidos)
    ordem = ordenacao_topologica(grafo)
    posicao = {parada: i for i, parada in enumerate(ordem)}
    for origem, destino, _peso in grafo.arestas():
        assert posicao[origem] < posicao[destino]
    assert posicao["coleta:Farmácia"] < posicao["entrega:1"]
    assert posicao["coleta:Farmácia"] < posicao["entrega:2"]
    assert posicao["coleta:Pizzaria"] < posicao["entrega:3"]


def teste_topologica_da_rodada_real():
    pedidos = carregar_pedidos()[:12]
    ordem = ordenar_paradas_da_rodada(pedidos)
    assert len(ordem) == len({p["loja"] for p in pedidos}) + len(pedidos)
    posicao = {parada: i for i, parada in enumerate(ordem)}
    for pedido in pedidos:
        assert posicao[f"coleta:{pedido['loja']}"] < posicao[f"entrega:{pedido['id']}"]


def teste_topologica_detecta_ciclo():
    grafo = Grafo()
    grafo.adicionar_aresta("coletar", "entregar")
    grafo.adicionar_aresta("entregar", "coletar")
    try:
        ordenacao_topologica(grafo)
    except CicloNoGrafoError:
        pass
    else:
        raise AssertionError("dependências cíclicas deveriam ser rejeitadas")



TESTES_BFS = [
    teste_bfs_minimiza_quarteiroes_e_nao_minutos,
    teste_bfs_respeita_sentido_das_ruas,
    teste_bfs_origem_igual_destino,
    teste_bfs_rejeita_esquinas_desconhecidas,
    teste_bfs_na_base_real,
    teste_topologica_respeita_coletas_e_entregas,
    teste_topologica_da_rodada_real,
    teste_topologica_detecta_ciclo,
]


def main():
    for teste in TESTES_BFS:
        teste()
        print(f"ok  {teste.__name__}")
    print(f"\nTodos os testes de BFS e ordenação topológica passaram. ({len(TESTES_BFS)} testes)")

if __name__ == "__main__":
    main()
