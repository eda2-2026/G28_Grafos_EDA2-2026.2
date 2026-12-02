"""Busca em profundidade (DFS) e o que ela responde no bairro.

A DFS explora o grafo em O(V + E) usando uma PILHA: vai o mais fundo possível
antes de voltar. Acha um caminho qualquer (normalmente longo), mas é a
ferramenta certa para descobrir O QUE É ALCANÇÁVEL. Ela não olha o peso das
arestas (os minutos).

É iterativa: num bairro grande (100 × 100 = 10.000 esquinas), uma DFS
recursiva estouraria o limite de recursão do Python (1.000 chamadas).
"""
from src.grafo import Rota, custo_do_caminho, reconstruir_caminho


def _rota(nome, grafo, origem, destino, pai, ordem):
    caminho = reconstruir_caminho(pai, origem, destino) if destino is not None else []
    return Rota(nome, origem, destino, caminho, ordem, custo_do_caminho(grafo, caminho))


def dfs(grafo, origem, destino=None, verbose=False):
    """Busca em profundidade com pilha explícita. Com destino, para ao chegar nele.

    Visita na mesma ordem da versão recursiva: os vizinhos são empilhados ao
    contrário, então o primeiro vizinho é o primeiro a sair da pilha.
    Devolve uma Rota com o caminho que a DFS encontrou (não é o mais curto).
    """
    pai = {}
    visitado = set()
    pilha = [(origem, None)]
    ordem = []
    while pilha:
        u, de_onde = pilha.pop()
        if u in visitado:
            continue
        visitado.add(u)
        if de_onde is not None:
            pai[u] = de_onde
        ordem.append(u)
        if u == destino:
            if verbose:
                print(f"    visita {u} | é o destino: para")
            break
        for v, _ in reversed(list(grafo.vizinhos(u))):
            if v not in visitado:
                pilha.append((v, u))
        if verbose:
            topo = [v for v, _ in pilha[-6:]]
            print(f"    visita {u} | pilha (topo à direita): [{'...' if len(pilha) > 6 else ''}"
                  f"{', '.join(topo)}]")
    return _rota("DFS", grafo, origem, destino, pai, ordem)


def alcancaveis(grafo, origem):
    """Todos os vértices que dá para alcançar saindo da origem (DFS)."""
    return set(dfs(grafo, origem).ordem_visita)


def analisar_alcance(grafo, base):
    """Onde o entregador consegue ir e voltar, partindo da base (a loja).

    Usa duas DFS: uma no grafo (aonde chego saindo da loja) e outra no grafo
    transposto (de onde consigo voltar para a loja). É o teste de conexidade
    forte visto em aula (seção 3.5 dos slides).

    Devolve um dict com conjuntos de vértices:
      ida_e_volta: chega e volta (componente fortemente conexa da loja);
      sem_volta: chega, mas não consegue voltar sem infração;
      sem_acesso: nem chega.
    """
    ida = alcancaveis(grafo, base)
    volta = alcancaveis(grafo.transposto(), base)
    todos = set(grafo.vertices())
    return {
        "ida_e_volta": ida & volta,
        "sem_volta": ida - volta,
        "sem_acesso": todos - ida,
    }


def bloqueios_criticos(grafo, base, bloqueios):
    """Simula cada bloqueio e diz quais deixam alguém sem acesso ou sem volta.

    bloqueios: dict {nome: [(u, v), ...]} com as arestas que somem juntas
    (uma rua de mão dupla interditada some nos dois sentidos).
    Para cada bloqueio, copia o grafo, tira as arestas e roda analisar_alcance
    (duas DFS). Custo: O(B · (V + E)) para B bloqueios.
    Devolve {nome: análise} só com os bloqueios que causam problema.
    """
    criticos = {}
    for nome, arestas in bloqueios.items():
        g = grafo.copia()
        for u, v in arestas:
            g.remover_aresta(u, v)
        analise = analisar_alcance(g, base)
        if analise["sem_volta"] or analise["sem_acesso"]:
            criticos[nome] = analise
    return criticos
