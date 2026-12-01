# G28_Grafos_EDA2-2026.2

Rotas de entrega num bairro usando **grafos**: BFS, DFS, Dijkstra e A* aplicados ao dia a dia de uma empresa de entregas.

## Cenário

Somos o time de tecnologia de uma empresa de entregas que atende as lojas de um bairro: uma farmácia, uma pizzaria e um mercado. Cada pedido precisa de uma rota da loja até o cliente. O bairro tem avenidas rápidas, ruas lentas, ruas de **mão única** e quarteirões **interditados por obra**.

Isso é um grafo: **cada esquina é um vértice** e **cada quarteirão é uma aresta**, com peso igual aos minutos de moto. A mão única deixa o grafo **dirigido**: dá para ir de A até B e não dar para voltar pelo mesmo caminho.

| Pergunta da empresa | Algoritmo | Quem faz |
|---|---|---|
| Qual rota passa por menos quarteirões? | BFS | Enzo |
| O motoboy consegue chegar no cliente **e voltar** para a loja? Que obra deixa cliente isolado? | DFS | Enzo |
| Qual é a rota mais rápida, em minutos? | Dijkstra | Luan |
| Dá para achar a rota mais rápida explorando menos esquinas? | A* | Luan |

**Objetivo:** implementar os quatro algoritmos sobre o mesmo bairro, mostrar o funcionamento passo a passo e comparar o tamanho da rota, o tempo de moto e quantas esquinas cada um precisa explorar.

## Base de dados

Base simulada de um bairro em grade, gerada por [`dados/gerar_base.py`](dados/gerar_base.py) com seed 42: rodar de novo gera os mesmos arquivos. As regras estão em [`src/bairro.py`](src/bairro.py).

| Arquivo | Conteúdo |
|---|---|
| [`dados/esquinas.csv`](dados/esquinas.csv) | 300 esquinas (15 × 20): `id, linha, coluna, nome` |
| [`dados/ruas.csv`](dados/ruas.csv) | 565 quarteirões: `origem, destino, tempo_min, via, tipo, mao, situacao` |
| [`dados/pedidos.csv`](dados/pedidos.csv) | 200 pedidos de um dia: `id, horario, loja, origem, destino` |

- **Avenidas** nas bordas e no meio do bairro: 1 min por quarteirão, mão dupla, nunca interditadas.
- **Ruas comuns:** 2 a 4 min por quarteirão. 120 são de mão única (`mao = unica`, só de `origem` para `destino`) e 32 estão em obra (`situacao = obra`).
- O `id` da esquina é `linha-coluna`: `03-04` é o cruzamento da linha 3 com a coluna 4.

## Divisão do trabalho

- **Enzo:** base de dados, grafo, BFS, DFS e análise de alcance, testes dessas partes e demonstração.
- **Luan:** Dijkstra, A*, benchmark com bairros de vários tamanhos, gráficos, análise e recomendação.

## Andamento

- [x] Base de dados do bairro
- [ ] Grafo em lista de adjacência
- [ ] BFS
- [ ] DFS e análise de alcance
- [ ] Demonstração da BFS e da DFS
- [ ] Dijkstra
- [ ] A*
- [ ] Benchmark e gráficos
- [ ] Análise e recomendação

## Integrantes

- Enzo Lopes ([@lopes061](https://github.com/lopes061))
- Luan Vinícius ([@luannvi](https://github.com/luannvi))

## Vídeo de Apresentação

(link do vídeo)
