"""Demonstração passo a passo: o bairro como grafo, a DFS e a conexidade forte.

Uso:  python main.py            (tudo de uma vez)
      python main.py --pausar   (espera ENTER entre as partes, bom para gravar o vídeo)
"""
import sys
from statistics import mean

from src.bairro import (LEGENDA, LOJAS, carregar_base, carregar_bairro, carregar_pedidos,
                        desenhar_mapa, id_esquina, montar_grafo, quarteiroes_abertos)
from src.buscas import analisar_alcance, bloqueios_criticos, dfs
from src.grafo import Grafo

PAUSAR = "--pausar" in sys.argv
PEDIDO_EXEMPLO = "78"      # Farmácia (03-04) -> cliente em 14-07, do outro lado do bairro


def titulo(texto):
    if PAUSAR:
        input("\n[ENTER para continuar]")
    print("\n" + "=" * 78 + f"\n{texto}\n" + "=" * 78)


def mini_bairro():
    """Pedaço de 5 esquinas para ver a pilha passo a passo.

    A ─5min─> B ─5min─> C <═2min═> E
    └─1min─> D ─1min─┘          (só C-E é mão dupla)
    """
    g = Grafo()
    g.adicionar_aresta("A", "B", 5)
    g.adicionar_aresta("A", "D", 1)
    g.adicionar_aresta("B", "C", 5)
    g.adicionar_aresta("D", "C", 1)
    g.adicionar_via_dupla("C", "E", 2)
    return g


def resumo_rota(rota):
    if not rota.encontrou:
        return f"  {rota.algoritmo}: não existe caminho ({rota.visitados} esquinas exploradas)"
    return (f"  {rota.algoritmo}: {rota.quarteiroes} quarteirões, {rota.tempo_min} min de moto, "
            f"{rota.visitados} esquinas exploradas")


def parte1(esquinas, ruas, g):
    titulo("PARTE 1 — O bairro vira um grafo")
    unicas = sum(r["mao"] == "unica" for r in ruas)
    obras = sum(r["situacao"] == "obra" for r in ruas)
    print(f"Esquinas (vértices): {len(g)}")
    print(f"Quarteirões na base: {len(ruas)} ({unicas} de mão única, {obras} interditados por obra)")
    print(f"Arestas no grafo dirigido: {g.num_arestas()} (mão dupla = 2 arestas, mão única = 1, obra = 0)")
    celulas = f"{len(g) ** 2:,}".replace(",", ".")
    print(f"Guardado em lista de adjacência: {len(g) + g.num_arestas()} entradas, "
          f"contra {celulas} células numa matriz de adjacência.")
    print("\nLojas: " + " | ".join(f"{n} ({id_esquina(*p)})" for n, p in LOJAS.items()) + "\n")
    print(desenhar_mapa(esquinas, ruas, lojas=[id_esquina(*p) for p in LOJAS.values()]))
    print(LEGENDA)


def quarteiroes_na_grade(g, a, b):
    """Distância na grade (linhas + colunas): nenhuma rota faz menos quarteirões que isso."""
    (l1, c1), (l2, c2) = g.posicao[a], g.posicao[b]
    return abs(l1 - l2) + abs(c1 - c2)


def parte2(esquinas, ruas, g, pedido):
    titulo("PARTE 2 — DFS: vai fundo antes de voltar")
    print("Mini bairro: A -> E. A DFS usa uma PILHA (topo à direita).\n")
    rota = dfs(mini_bairro(), "A", "E", verbose=True)
    print(f"\n  rota: {' -> '.join(rota.caminho)}")
    print(f"  Sem destino, a ordem completa é {' -> '.join(dfs(mini_bairro(), 'A').ordem_visita)}:"
          " D só é visitado depois de esgotar o ramo de B.")

    print(f"\nPedido {pedido['id']} ({pedido['horario']}): {pedido['loja']} -> cliente em "
          f"{g.rotulo(pedido['destino'])} ({pedido['destino']})\n")
    rota = dfs(g, pedido["origem"], pedido["destino"])
    print(desenhar_mapa(esquinas, ruas, rota.caminho, rota.ordem_visita,
                        origem=pedido["origem"], destino=pedido["destino"]))
    print(LEGENDA)
    print("\n" + resumo_rota(rota))
    minimo = quarteiroes_na_grade(g, pedido["origem"], pedido["destino"])
    print(f"  Na grade, as duas esquinas estão a {minimo} quarteirões. A DFS chega, mas por um caminho"
          f" {rota.quarteiroes / minimo:.0f} vezes mais longo: ela segue a primeira rua que encontra até o fim.")

    print("\nOs 200 pedidos do dia (média por pedido):")
    pedidos = carregar_pedidos()
    rotas = [dfs(g, p["origem"], p["destino"]) for p in pedidos]
    grade = mean(quarteiroes_na_grade(g, p["origem"], p["destino"]) for p in pedidos)

    def br(x):
        return f"{x:.1f}".replace(".", ",")
    print(f"  DFS: {br(mean(r.quarteiroes for r in rotas))} quarteirões, {br(mean(r.tempo_min for r in rotas))} min,"
          f" {br(mean(r.visitados for r in rotas))} esquinas exploradas")
    print(f"  Distância na grade: {br(grade)} quarteirões (nenhuma rota faz menos que isso)")
    print("  Para ROTA a DFS é ruim. Onde ela é a ferramenta certa vem na próxima parte.")


def parte3(esquinas, ruas, g):
    titulo("PARTE 3 — Conexidade forte: o entregador chega E volta?")
    print("É onde a DFS é a ferramenta certa. Duas DFS: uma no grafo (aonde chego saindo da")
    print("loja) e outra no grafo com as setas invertidas (de onde consigo voltar para a loja).\n")
    todas_atendidas = True
    for nome, posicao in LOJAS.items():
        a = analisar_alcance(g, id_esquina(*posicao))
        todas_atendidas &= len(a["ida_e_volta"]) == len(g)
        print(f"  {nome:24} ida e volta: {len(a['ida_e_volta'])} | sem volta: {len(a['sem_volta'])}"
              f" | sem acesso: {len(a['sem_acesso'])}")
    print("  Hoje o bairro inteiro é atendido." if todas_atendidas
          else "  Hoje já há esquinas que alguma loja não atende.")

    loja = id_esquina(*LOJAS["Farmácia Bem Estar"])
    bloqueios = quarteiroes_abertos(ruas)
    criticos = bloqueios_criticos(g, loja, bloqueios)
    pedidos = carregar_pedidos()
    print(f"\nE se a prefeitura interditar um quarteirão? Simulei os {len(bloqueios)} quarteirões de rua")
    print(f"abertos, um de cada vez (2 DFS por simulação). {len(criticos)} são CRÍTICOS:\n")
    print(f"  {'quarteirão':34}{'fica sem acesso':>17}{'fica sem volta':>16}{'pedidos/dia':>13}")
    for (via, origem, destino), a in criticos.items():
        isoladas = a["sem_acesso"] | a["sem_volta"]
        afetados = sum(p["destino"] in isoladas for p in pedidos)
        print(f"  {via + ' ' + origem + ' / ' + destino:34}{', '.join(sorted(a['sem_acesso'])) or '-':>17}"
              f"{', '.join(sorted(a['sem_volta'])) or '-':>16}{afetados:>13}")

    (via, origem, destino), a = next(iter((k, v) for k, v in criticos.items() if v["sem_volta"]))
    ruas_obra = [dict(r, situacao="obra") if (r["via"], r["origem"], r["destino"]) == (via, origem, destino)
                 else r for r in ruas]
    isoladas = a["sem_volta"] | a["sem_acesso"]
    print(f"\nExemplo: obra na {via}, entre {origem} e {destino}. Dá para chegar em "
          f"{', '.join(sorted(isoladas))},")
    print("mas não existe caminho de volta para a loja: o motoboy entra e só sai na contramão.\n")
    print(desenhar_mapa(esquinas, ruas_obra, marcados=isoladas, lojas=[loja]))
    print(LEGENDA)
    g_obra = montar_grafo(esquinas, ruas_obra)
    assert analisar_alcance(g_obra, loja)["sem_volta"] == a["sem_volta"]
    print("\nCom isso a empresa sabe, antes da obra começar, quais clientes avisar e onde")
    print("não aceitar pedido de entrega.")


def main():
    esquinas, ruas = carregar_base()
    g = carregar_bairro()
    pedido = next(p for p in carregar_pedidos() if p["id"] == PEDIDO_EXEMPLO)
    parte1(esquinas, ruas, g)
    parte2(esquinas, ruas, g, pedido)
    parte3(esquinas, ruas, g)


if __name__ == "__main__":
    main()
