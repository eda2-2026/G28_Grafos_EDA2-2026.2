"""Testes de corretude do grafo e das buscas.

Roda com: python testes.py

Os resultados das buscas são conferidos contra uma resposta de referência
calculada de outro jeito (força bruta), em grafos pequenos e no bairro da base.
"""

import random

from src.bairro import (LOJAS, carregar_base, carregar_bairro, carregar_pedidos,
                        gerar_bairro, gerar_pedidos, id_esquina, montar_grafo,
                        quarteiroes_abertos)
from src.buscas import alcancaveis, analisar_alcance, bloqueios_criticos, dfs
from src.grafo import Grafo, custo_do_caminho
from testes_bfs import TESTES_BFS

SEMENTE = 42


# ----------------------------------------------------------------------
# Auxiliares
# ----------------------------------------------------------------------
def teste(funcao):
    TESTES.append(funcao)
    return funcao


TESTES = []


def grafo_aleatorio(n, m, seed):
    rnd = random.Random(seed)
    g = Grafo()
    for v in range(n):
        g.adicionar_vertice(v)
    for _ in range(m):
        g.adicionar_aresta(rnd.randrange(n), rnd.randrange(n), rnd.randint(1, 9))
    return g


def alcance_forca_bruta(grafo, origem):
    """Tudo que dá para alcançar, sem pilha nem fila: repete "entra quem tem aresta
    vindo do conjunto" até nada mudar."""
    arestas = grafo.arestas()
    alcance = {origem}
    while True:
        novos = {v for u, v, _ in arestas if u in alcance} - alcance
        if not novos:
            return alcance
        alcance |= novos


def conferir_caminho(grafo, rota):
    """O caminho começa na origem, termina no destino e só usa arestas do grafo."""
    assert rota.caminho[0] == rota.origem and rota.caminho[-1] == rota.destino
    assert rota.tempo_min == custo_do_caminho(grafo, rota.caminho)
    assert len(set(rota.caminho)) == len(rota.caminho), "caminho repete vértice"


def mini_bairro():
    """A -> B -> C, A -> D -> C, C <-> E, e F isolado.

    A ── B ── C ══ E
     \\       /
      D ────
    """
    g = Grafo()
    g.adicionar_aresta("A", "B", 5)
    g.adicionar_aresta("A", "D", 1)
    g.adicionar_aresta("B", "C", 5)
    g.adicionar_aresta("D", "C", 1)
    g.adicionar_via_dupla("C", "E", 2)
    g.adicionar_vertice("F")
    return g


# ----------------------------------------------------------------------
# Grafo
# ----------------------------------------------------------------------
@teste
def grafo_basico():
    g = mini_bairro()
    assert len(g) == 6 and g.num_arestas() == 6
    assert g.tem_aresta("A", "B") and not g.tem_aresta("B", "A")      # mão única
    assert g.tem_aresta("C", "E") and g.tem_aresta("E", "C")          # mão dupla
    assert g.peso("A", "D") == 1
    assert [v for v, _ in g.vizinhos("A")] == ["B", "D"]              # ordem de criação
    assert g.grau_saida("F") == 0
    assert g.remover_aresta("A", "B") and not g.remover_aresta("A", "B")
    assert g.num_arestas() == 5


@teste
def transposto_e_copia():
    g = grafo_aleatorio(30, 90, SEMENTE)
    t = g.transposto()
    assert sorted(t.arestas()) == sorted((v, u, p) for u, v, p in g.arestas())
    assert sorted(t.transposto().arestas()) == sorted(g.arestas())
    c = g.copia()
    u, v, _ = c.arestas()[0]
    c.remover_aresta(u, v)
    assert g.tem_aresta(u, v), "mexer na cópia não pode mudar o original"


@teste
def custo_do_caminho_confere_arestas():
    g = mini_bairro()
    assert custo_do_caminho(g, ["A", "D", "C", "E"]) == 4
    assert custo_do_caminho(g, ["A"]) == 0 and custo_do_caminho(g, []) == 0
    try:
        custo_do_caminho(g, ["A", "C"])
    except ValueError:
        pass
    else:
        raise AssertionError("A -> C não existe e passou")


# ----------------------------------------------------------------------
# Base de dados
# ----------------------------------------------------------------------
@teste
def gerador_deterministico():
    assert gerar_bairro() == gerar_bairro()
    esquinas, _ = gerar_bairro()
    assert gerar_pedidos(esquinas) == gerar_pedidos(esquinas)
    assert gerar_bairro(seed=7) != gerar_bairro()


@teste
def csv_igual_ao_gerador():
    esquinas, ruas = carregar_base()
    geradas, ruas_geradas = gerar_bairro()
    assert [e["id"] for e in esquinas] == [e["id"] for e in geradas]
    assert [(r["origem"], r["destino"], int(r["tempo_min"]), r["mao"], r["situacao"]) for r in ruas] == \
           [(r["origem"], r["destino"], r["tempo_min"], r["mao"], r["situacao"]) for r in ruas_geradas]


@teste
def regras_da_base():
    esquinas, ruas = carregar_base()
    assert len(esquinas) == 300 and len({e["id"] for e in esquinas}) == 300
    for r in ruas:
        if r["tipo"] == "avenida":
            assert r["mao"] == "dupla" and r["situacao"] == "livre" and r["tempo_min"] == "1"
        else:
            assert 2 <= int(r["tempo_min"]) <= 4
    pedidos = carregar_pedidos()
    ids = {e["id"] for e in esquinas}
    assert len(pedidos) == 200
    assert all(p["origem"] in ids and p["destino"] in ids and p["origem"] != p["destino"] for p in pedidos)


@teste
def grafo_do_bairro():
    esquinas, ruas = carregar_base()
    g = carregar_bairro()
    livres = [r for r in ruas if r["situacao"] == "livre"]
    esperado = sum(2 if r["mao"] == "dupla" else 1 for r in livres)
    assert len(g) == 300 and g.num_arestas() == esperado
    for r in ruas:
        if r["situacao"] == "obra":
            assert not g.tem_aresta(r["origem"], r["destino"])
        elif r["mao"] == "unica":
            assert g.tem_aresta(r["origem"], r["destino"]) and not g.tem_aresta(r["destino"], r["origem"])
    assert carregar_bairro(com_obras=True).num_arestas() > g.num_arestas()


# ----------------------------------------------------------------------
# DFS
# ----------------------------------------------------------------------
@teste
def dfs_mini_bairro():
    g = mini_bairro()
    rota = dfs(g, "A")
    assert rota.ordem_visita == ["A", "B", "C", "E", "D"]   # vai fundo por B antes de D
    rota = dfs(g, "A", "E")
    assert rota.caminho == ["A", "B", "C", "E"]
    assert dfs(g, "A", "A").caminho == ["A"]
    assert not dfs(g, "A", "F").encontrou
    assert alcancaveis(g, "A") == {"A", "B", "C", "D", "E"}
    assert alcancaveis(g, "E") == {"C", "E"}


@teste
def dfs_mesma_ordem_da_recursiva():
    def recursiva(g, v, visitado, ordem):
        visitado.add(v)
        ordem.append(v)
        for w, _ in g.vizinhos(v):
            if w not in visitado:
                recursiva(g, w, visitado, ordem)
        return ordem

    for seed in range(20):
        g = grafo_aleatorio(40, 100, seed)
        assert dfs(g, 0).ordem_visita == recursiva(g, 0, set(), [])


@teste
def dfs_alcance_igual_forca_bruta():
    for seed in range(20):
        g = grafo_aleatorio(40, 70, seed)
        assert alcancaveis(g, 0) == alcance_forca_bruta(g, 0)
        for destino in range(40):
            rota = dfs(g, 0, destino)
            if rota.encontrou:
                conferir_caminho(g, rota)


@teste
def dfs_nao_estoura_recursao():
    g = Grafo()
    for i in range(20_000):                      # uma rua comprida de 20.000 esquinas
        g.adicionar_aresta(i, i + 1)
    assert dfs(g, 0, 20_000).quarteiroes == 20_000


# ----------------------------------------------------------------------
# Alcance (DFS no grafo e no transposto) e bloqueios
# ----------------------------------------------------------------------
@teste
def analise_de_alcance():
    g = mini_bairro()
    a = analisar_alcance(g, "C")
    assert a == {"ida_e_volta": {"C", "E"}, "sem_volta": set(), "sem_acesso": {"A", "B", "D", "F"}}
    g.adicionar_aresta("E", "G")                 # G: entra por mão única e não sai
    a = analisar_alcance(g, "C")
    assert a["sem_volta"] == {"G"}


@teste
def alcance_no_bairro():
    g = carregar_bairro()
    for posicao in LOJAS.values():
        a = analisar_alcance(g, id_esquina(*posicao))
        assert len(a["ida_e_volta"]) == 300      # hoje toda esquina é atendida


@teste
def bloqueios_criticos_no_bairro():
    esquinas, ruas = carregar_base()
    g = carregar_bairro()
    loja = id_esquina(*LOJAS["Farmácia Bem Estar"])
    bloqueios = quarteiroes_abertos(ruas)
    criticos = bloqueios_criticos(g, loja, bloqueios)
    assert len(bloqueios) == 434 and len(criticos) == 17
    # conferência independente, para TODOS os 434: fecha o quarteirão no CSV,
    # remonta o grafo e mede ida e volta por força bruta (sem usar a DFS)
    esperado = {}
    for (via, origem, destino) in bloqueios:
        ruas2 = [dict(r, situacao="obra") if (r["via"], r["origem"], r["destino"]) == (via, origem, destino)
                 else r for r in ruas]
        g2 = montar_grafo(esquinas, ruas2)
        ida, volta = alcance_forca_bruta(g2, loja), alcance_forca_bruta(g2.transposto(), loja)
        if ida != set(g2.vertices()) or volta != set(g2.vertices()):
            esperado[(via, origem, destino)] = {"ida_e_volta": ida & volta, "sem_volta": ida - volta,
                                                "sem_acesso": set(g2.vertices()) - ida}
    assert criticos == esperado


# ----------------------------------------------------------------------
def main():
    todos = TESTES + TESTES_BFS
    for funcao in todos:
        funcao()
        print(f"  ok  {funcao.__name__}")
    print(f"\n{len(todos)} testes. Todos os testes passaram.")


if __name__ == "__main__":
    main()
