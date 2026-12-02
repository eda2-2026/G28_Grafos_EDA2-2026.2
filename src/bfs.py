# busca em largura para encontrar uma rota com menos quarteirões
# BFS percorre o grafo por camadas e devolve um caminho com o menor número de arestas
# os pesos (minutos) não influenciam a escolha da rota; são somados depois para informar o tempo estimado do caminho encontrado

from collections import deque
from src.grafo import Rota, custo_do_caminho, reconstruir_caminho

def busca_em_largura(grafo, origem, destino, verbose=False):
# encontra um caminho dirigido de ``origem`` a ``destino`` com menos arestas
# devolve um objeto :class:`Rota`; se não existir caminho, ``caminho`` fica vazio
# ``ordem_visita`` contém os vértices descobertos, na ordem em que entraram na busca

    if origem not in grafo:
        raise ValueError(f"origem não existe no grafo: {origem}")
    if destino not in grafo:
        raise ValueError(f"destino não existe no grafo: {destino}")

    fila = deque([origem])
    pai = {origem: None}
    ordem_visita = [origem]
    encontrou = origem == destino

    if verbose:
        print(f"[BFS] fila inicial: [{grafo.rotulo(origem)}]")

    while fila and not encontrou:
        atual = fila.popleft()
        if verbose:
            print(f"[BFS] retira {grafo.rotulo(atual)} da fila")

        for vizinho, _peso in grafo.vizinhos(atual):
            if vizinho in pai:
                continue
            pai[vizinho] = atual
            ordem_visita.append(vizinho)
            if verbose:
                print(
                    f"[BFS] descobre {grafo.rotulo(vizinho)} "
                    f"(veio de {grafo.rotulo(atual)})"
                )
            if vizinho == destino:
                encontrou = True
                break
            fila.append(vizinho)

    caminho = reconstruir_caminho(pai, origem, destino) if encontrou else []
    tempo_min = custo_do_caminho(grafo, caminho) if caminho else 0
    if verbose:
        if caminho:
            nomes = " -> ".join(grafo.rotulo(v) for v in caminho)
            print(f"[BFS] rota com {len(caminho) - 1} quarteirões: {nomes}")
        else:
            print(f"[BFS] não há caminho de {grafo.rotulo(origem)} até {grafo.rotulo(destino)}")

    return Rota(
        algoritmo="BFS",
        origem=origem,
        destino=destino,
        caminho=caminho,
        ordem_visita=ordem_visita,
        tempo_min=tempo_min,
    )

# alias curto para uso em demonstrações e scripts
bfs = busca_em_largura
