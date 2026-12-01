"""Grafo dirigido e ponderado, guardado em lista de adjacência.

Cada vértice aponta para um dicionário {vizinho: peso}. Assim:
  - percorrer os vizinhos de v custa O(grau de v), que é o que BFS e DFS
    fazem o tempo todo;
  - saber se a aresta u -> v existe custa O(1);
  - a memória é O(V + E). Uma matriz de adjacência gastaria O(V²): no bairro,
    300 esquinas viram 90.000 células, e quase todas ficariam vazias (cada
    esquina tem no máximo 4 vizinhas).

Rua de mão dupla vira duas arestas (ida e volta); mão única, uma aresta só.
"""
from dataclasses import dataclass, field


class Grafo:
    def __init__(self):
        self._adj = {}           # vértice -> {vizinho: peso}
        self.posicao = {}        # vértice -> (linha, coluna), usado no desenho do mapa
        self.nome = {}           # vértice -> nome legível

    # ------------------------------------------------------------------
    # Montagem
    # ------------------------------------------------------------------
    def adicionar_vertice(self, v, posicao=None, nome=None):
        self._adj.setdefault(v, {})
        if posicao is not None:
            self.posicao[v] = posicao
        if nome is not None:
            self.nome[v] = nome

    def adicionar_aresta(self, u, v, peso=1):
        """Aresta dirigida u -> v. Cria os vértices se ainda não existirem."""
        self.adicionar_vertice(u)
        self.adicionar_vertice(v)
        self._adj[u][v] = peso

    def adicionar_via_dupla(self, u, v, peso=1):
        self.adicionar_aresta(u, v, peso)
        self.adicionar_aresta(v, u, peso)

    def remover_aresta(self, u, v):
        """Remove u -> v (ex.: rua interditada). Devolve True se existia."""
        return self._adj.get(u, {}).pop(v, None) is not None

    # ------------------------------------------------------------------
    # Consulta
    # ------------------------------------------------------------------
    def vizinhos(self, v):
        """Pares (vizinho, peso), na ordem em que as arestas foram criadas."""
        return self._adj[v].items()

    def peso(self, u, v):
        return self._adj[u][v]

    def tem_aresta(self, u, v):
        return v in self._adj.get(u, {})

    def vertices(self):
        return list(self._adj)

    def arestas(self):
        return [(u, v, p) for u, viz in self._adj.items() for v, p in viz.items()]

    def num_arestas(self):
        return sum(len(viz) for viz in self._adj.values())

    def grau_saida(self, v):
        return len(self._adj[v])

    def copia(self):
        c = Grafo()
        for v in self._adj:
            c.adicionar_vertice(v, self.posicao.get(v), self.nome.get(v))
        for u, v, p in self.arestas():
            c.adicionar_aresta(u, v, p)
        return c

    def transposto(self):
        """Mesmo grafo com todas as arestas invertidas (u -> v vira v -> u)."""
        t = Grafo()
        for v in self._adj:
            t.adicionar_vertice(v, self.posicao.get(v), self.nome.get(v))
        for u, v, p in self.arestas():
            t.adicionar_aresta(v, u, p)
        return t

    def rotulo(self, v):
        return self.nome.get(v, str(v))

    def __contains__(self, v):
        return v in self._adj

    def __len__(self):
        return len(self._adj)


@dataclass
class Rota:
    """Resultado de uma busca de caminho, igual para todos os algoritmos.

    caminho: vértices da origem ao destino ([] se não existe caminho).
    ordem_visita: vértices na ordem em que o algoritmo os explorou.
    tempo_min: soma dos pesos das arestas do caminho.
    """
    algoritmo: str
    origem: object
    destino: object
    caminho: list = field(default_factory=list)
    ordem_visita: list = field(default_factory=list)
    tempo_min: float = 0

    @property
    def encontrou(self):
        return bool(self.caminho)

    @property
    def quarteiroes(self):
        """Número de arestas do caminho."""
        return max(len(self.caminho) - 1, 0)

    @property
    def visitados(self):
        """Quantos vértices o algoritmo precisou explorar."""
        return len(self.ordem_visita)


def custo_do_caminho(grafo, caminho):
    """Soma dos pesos; levanta erro se algum passo não for uma aresta do grafo."""
    total = 0
    for u, v in zip(caminho, caminho[1:]):
        if not grafo.tem_aresta(u, v):
            raise ValueError(f"o caminho usa {u} -> {v}, que não é aresta do grafo")
        total += grafo.peso(u, v)
    return total


def reconstruir_caminho(pai, origem, destino):
    """Volta pelo dicionário pai (filho -> pai) do destino até a origem."""
    if destino not in pai and destino != origem:
        return []
    caminho = [destino]
    while caminho[-1] != origem:
        caminho.append(pai[caminho[-1]])
    caminho.reverse()
    return caminho
