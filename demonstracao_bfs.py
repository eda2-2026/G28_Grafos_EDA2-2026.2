"""demonstra BFS no bairro real e topologia de uma rodada de pedidos"""

from src.bairro import carregar_bairro, carregar_pedidos
from src.bfs import busca_em_largura
from src.entregas import grafo_dependencias_entregas
from src.ordenacao_topologica import ordenacao_topologica


def main():
    grafo = carregar_bairro()
    pedidos = carregar_pedidos()

    print("=" * 72)
    print("1. BFS: rota com menos quarteirões no primeiro pedido da base")
    print("=" * 72)
    pedido = pedidos[0]
    rota = busca_em_largura(grafo, pedido["origem"], pedido["destino"], verbose=True)
    print(
        f"\nPedido {pedido['id']} ({pedido['loja']}): "
        f"{rota.quarteiroes} quarteirões, {rota.tempo_min} minutos estimados, "
        f"{rota.visitados} esquinas visitadas."
    )

    print("\n" + "=" * 72)
    print("2. Ordenação topológica: coletas antes das entregas")
    print("=" * 72)
    rodada = pedidos[:8]
    dag = grafo_dependencias_entregas(rodada)
    ordem = ordenacao_topologica(dag, verbose=True)
    print("\nSequência válida de paradas:")
    for numero, parada in enumerate(ordem, start=1):
        print(f"  {numero}. {dag.rotulo(parada)}")


if __name__ == "__main__":
    main()
