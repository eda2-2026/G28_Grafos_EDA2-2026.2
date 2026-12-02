"""
ordenação topológica de dependências entre paradas de entrega

uma aresta ``u -> v`` significa que a parada ``u`` precisa acontecer antes
da parada ``v``. Kahn usa os graus de entrada para produzir uma ordem válida
ou detectar dependências impossíveis (ciclos)
"""

from collections import deque


class CicloNoGrafoError(ValueError):
    """levantado quando o grafo de precedências contém um ciclo"""


def ordenacao_topologica(grafo, verbose=False):
    """
    devolve os vértices em uma ordem que respeita todas as arestas dirigidas

    a ordem é determinística: entre paradas sem dependências, preserva a
    ordem de inserção no grafo

    levanta :class:`CicloNoGrafoError` se não existir uma ordem válida
    """
    vertices = grafo.vertices()
    grau_entrada = {v: 0 for v in vertices}
    for _origem, destino, _peso in grafo.arestas():
        grau_entrada[destino] += 1

    fila = deque(v for v in vertices if grau_entrada[v] == 0)
    ordem = []
    if verbose:
        print("[Topo] paradas sem pré-requisitos:", ", ".join(grafo.rotulo(v) for v in fila))

    while fila:
        atual = fila.popleft()
        ordem.append(atual)
        if verbose:
            print(f"[Topo] realiza {grafo.rotulo(atual)}")
        for vizinho, _peso in grafo.vizinhos(atual):
            grau_entrada[vizinho] -= 1
            if grau_entrada[vizinho] == 0:
                fila.append(vizinho)
                if verbose:
                    print(f"[Topo] libera {grafo.rotulo(vizinho)}")

    if len(ordem) != len(vertices):
        bloqueados = [grafo.rotulo(v) for v in vertices if grau_entrada[v] > 0]
        raise CicloNoGrafoError(
            "não existe ordem de paradas: há dependências cíclicas envolvendo "
            + ", ".join(bloqueados)
        )
    return ordem
