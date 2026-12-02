"""grafo de precedências para uma rodada que coleta pedidos antes de entregar"""

from src.grafo import Grafo
from src.ordenacao_topologica import ordenacao_topologica


def grafo_dependencias_entregas(pedidos):
    """monta uma parada de coleta por loja e uma parada de entrega por pedido

    cada aresta coleta -> entrega garante que os pedidos sejam retirados da
    loja antes de serem levados ao cliente. O grafo expressa precedência; não
    calcula a rota geográfica entre as paradas
    """
    grafo = Grafo()
    lojas = {}
    ids_pedidos = set()

    for pedido in pedidos:
        id_pedido = str(pedido["id"])
        loja = pedido["loja"]
        if id_pedido in ids_pedidos:
            raise ValueError(f"id de pedido repetido: {id_pedido}")
        ids_pedidos.add(id_pedido)

        coleta = lojas.get(loja)
        if coleta is None:
            coleta = f"coleta:{loja}"
            lojas[loja] = coleta
            grafo.adicionar_vertice(coleta, nome=f"Coletar pedidos em {loja}")

        entrega = f"entrega:{id_pedido}"
        grafo.adicionar_vertice(
            entrega,
            nome=f"Entregar pedido {id_pedido} ao cliente em {pedido['destino']}",
        )
        grafo.adicionar_aresta(coleta, entrega, peso=0)

    return grafo


def ordenar_paradas_da_rodada(pedidos, verbose=False):
    """devolve paradas válidas para coletar nas lojas antes das entregas"""
    grafo = grafo_dependencias_entregas(pedidos)
    return ordenacao_topologica(grafo, verbose=verbose)
