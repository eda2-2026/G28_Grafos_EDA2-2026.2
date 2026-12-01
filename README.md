# G28_Grafos_EDA2-2026.2

Rotas de entrega num bairro usando **grafos**: BFS, DFS, conexidade forte e ordenação topológica aplicadas ao dia a dia de uma empresa de entregas.

## Cenário

Somos o time de tecnologia de uma empresa de entregas que atende as lojas de um bairro: uma farmácia, uma pizzaria e um mercado. Cada pedido precisa de uma rota da loja até o cliente. O bairro tem avenidas rápidas, ruas lentas, ruas de **mão única** e quarteirões **interditados por obra**.

Isso é um grafo: **cada esquina é um vértice** e **cada quarteirão é uma aresta**, com peso igual aos minutos de moto. A mão única deixa o grafo **dirigido**: dá para ir de A até B e não dar para voltar pelo mesmo caminho.

| Pergunta da empresa | Algoritmo | Quem faz |
|---|---|---|
| Qual rota passa por menos quarteirões? | BFS | Luan |
| O motoboy consegue chegar no cliente **e voltar** para a loja? Que obra deixa cliente isolado? | DFS (conexidade forte) | Enzo |
| Em que ordem fazer as paradas de uma rodada com vários pedidos, coletando na loja antes de entregar? | Ordenação topológica | Luan |

**Objetivo:** aplicar os algoritmos de grafos vistos em aula ao mesmo bairro, mostrar o funcionamento passo a passo e comparar o tamanho da rota, o tempo de moto e quantas esquinas cada um precisa explorar.

A base teórica são os slides da disciplina (Kleinberg & Tardos, *Algorithm Design*, cap. 3). A seção do grafo e a de cada algoritmo dizem qual parte dos slides usam.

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

- **Enzo:** base de dados, grafo, DFS, conexidade forte e quarteirões críticos, testes dessas partes e demonstração.
- **Luan:** BFS (rota com menos quarteirões), ordenação topológica das paradas de uma rodada de entregas, benchmark com bairros de vários tamanhos, comparação BFS × DFS, gráficos, análise e recomendação.

## Andamento

- [x] Base de dados do bairro
- [ ] Grafo em lista de adjacência
- [ ] DFS, conexidade forte e quarteirões críticos
- [ ] Demonstração da DFS e da conexidade forte
- [ ] BFS
- [ ] Ordenação topológica das paradas
- [ ] Benchmark, comparação BFS × DFS e gráficos
- [ ] Análise e recomendação

## Integrantes

- Enzo Lopes ([@lopes061](https://github.com/lopes061))
- Luan Vinícius ([@luannvi](https://github.com/luannvi))

## Vídeo de Apresentação

(link do vídeo)
