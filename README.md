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

## Estrutura e como rodar

```
├── dados/                  # base CSV e gerador
├── src/
│   ├── grafo.py            # Grafo (lista de adjacência) e Rota (resultado comum das buscas)
│   ├── bairro.py           # base, CSV, grafo e desenho do mapa
│   ├── buscas.py           # DFS, alcance e bloqueios críticos
│   ├── bfs.py              # busca em largura para menos quarteirões
│   ├── entregas.py         # dependências entre coletas e entregas
│   └── ordenacao_topologica.py # ordem válida das paradas
├── assets/                 # dados e gráfico do benchmark BFS × DFS
├── comparacao.py           # benchmark de BFS e DFS
├── demonstracao_bfs.py     # demonstração da parte de BFS
├── main.py                 # demonstração da DFS e da conexidade forte
├── plot_resultados.py      # gera os gráficos do benchmark
├── testes.py               # runner único dos testes do projeto
└── testes_bfs.py           # casos de teste de BFS e ordenação topológica
```

```bash
python main.py              # demonstração (Python 3.10+, sem bibliotecas externas)
python main.py --pausar     # espera ENTER entre as partes
python testes.py            # "Todos os testes passaram."
python dados/gerar_base.py  # gera a base de novo (mesmo resultado)
```

## Grafo

[`src/grafo.py`](src/grafo.py) · **Lista de adjacência:** cada esquina guarda um dicionário `{vizinha: minutos}`. Slides: seção 3.1, representação por lista e por matriz de adjacência.

| | Lista de adjacência | Matriz de adjacência |
|---|---|---|
| Memória | O(V + E): 300 + 957 entradas | O(V²): 90.000 células, mais de 98% vazias |
| Percorrer os vizinhos de uma esquina | O(grau), no máximo 4 | O(V), sempre 300 |
| Saber se a rua u → v existe | O(1) (dicionário) | O(1) |

BFS e DFS passam o tempo todo percorrendo vizinhos, então a lista é a escolha certa para um mapa de ruas, onde cada esquina tem poucas vizinhas.

Ao montar o grafo, mão dupla vira duas arestas (ida e volta), mão única vira uma, e quarteirão em obra não entra. Os 565 quarteirões viram **957 arestas**.

As buscas devolvem uma `Rota`: caminho, minutos (soma dos pesos), quarteirões (número de arestas) e a ordem em que explorou as esquinas. Assim a DFS e a BFS são comparadas pelos mesmos números.

## DFS

[`src/buscas.py`](src/buscas.py) · **Busca em profundidade com pilha.** Segue a primeira rua que encontra até não ter mais para onde ir, e só então volta. Custo O(V + E). A pilha é explícita, e não recursão: num bairro grande, a versão recursiva estouraria o limite de 1.000 chamadas do Python. A ordem de visita é a mesma da versão recursiva dos slides (seção 3.2), e há um teste que confere isso.

**Para rota, a DFS é ruim.** No pedido 78, da farmácia até o outro lado do bairro, as duas esquinas estão a 14 quarteirões na grade. A DFS chega por um caminho de 252 quarteirões, 656 min. Na média dos 200 pedidos, ela faz 129,5 quarteirões (330,8 min) e explora 156,2 esquinas, enquanto a distância na grade é de 10,4 quarteirões.

**Para alcance, a DFS é a ferramenta certa.** Com mão única, chegar não garante voltar. São duas DFS:

1. no grafo, saindo da loja: aonde o motoboy **chega**;
2. no grafo **transposto** (todas as setas invertidas), saindo da loja: de onde ele **consegue voltar**.

Quem está nas duas tem ida e volta e forma a **componente fortemente conexa** da loja. É o teste de conexidade forte dos slides (seção 3.5): escolhe um vértice s e faz uma busca no grafo e outra no grafo invertido. Hoje, as 300 esquinas têm ida e volta para as três lojas.

**E se a prefeitura interditar um quarteirão?** O programa simula o fechamento de cada um dos 434 quarteirões de rua abertos, um de cada vez, com 2 DFS por simulação. **17 são críticos:** se fecharem, alguma esquina fica sem acesso ou sem volta. Exemplo: com obra na Rua 1 entre `01-03` e `01-02`, dá para chegar em `01-03`, mas não dá para voltar sem andar na contramão. Assim a empresa sabe, antes de a obra começar, quais clientes avisar.

## Demonstração da DFS e da conexidade forte

`python main.py` desenha o bairro no terminal e mostra:

1. **O bairro como grafo:** contagens e o mapa com avenidas, mão única, obras e lojas.
2. **DFS:** a pilha passo a passo num mini bairro, a rota longa do pedido 78 no mapa e a média dos 200 pedidos.
3. **Conexidade forte:** ida e volta das três lojas, os 17 quarteirões críticos e o mapa com a esquina que fica presa.

`python testes.py` roda todos os testes do projeto. Nos 14 do grafo, da base e da DFS, a DFS é conferida contra a versão recursiva, e o alcance dela contra uma força bruta (repete "entra quem tem aresta vindo do conjunto" até nada mudar) em grafos aleatórios. Os bloqueios críticos são refeitos do zero: cada quarteirão é fechado na base, o grafo é remontado e o alcance é medido pela força bruta, sem usar a DFS.

## BFS

Arquivo: [`src/bfs.py`](src/bfs.py)

`busca_em_largura(grafo, origem, destino)` usa uma fila FIFO e percorre o bairro por camadas: primeiro visita as esquinas a um quarteirão da origem, depois as que estão a dois, e assim por diante. Ao descobrir uma esquina, guarda de qual outra veio; quando encontra o cliente, reconstrói a rota por esses predecessores. Como o grafo é dirigido, a BFS segue o sentido das ruas de mão única. Se não houver caminho, devolve uma `Rota` sem caminho.

Neste trabalho, a BFS minimiza **o número de quarteirões**, não os minutos. Ela ignora o peso durante a busca e soma os minutos das ruas escolhidas ao final. Assim, a rota sempre tem o menor número de arestas; ela não garante o menor tempo de moto quando ruas diferentes têm pesos diferentes. A `Rota` também guarda a ordem e o número de esquinas descobertas.

### Demonstração e testes

```bash
python demonstracao_bfs.py
python testes.py
```

`demonstracao_bfs.py` acompanha a BFS no primeiro pedido real, mostrando a fila e as esquinas descobertas; em seguida, mostra a ordem das coletas e entregas de uma rodada. `testes.py` executa os testes do grafo, da base e da DFS junto com os oito testes de BFS e ordenação topológica. Os casos ficam organizados em `testes_bfs.py`; use `python testes.py` para rodar a suíte completa.

## Ordenação topológica

Arquivos: [`src/ordenacao_topologica.py`](src/ordenacao_topologica.py) e [`src/entregas.py`](src/entregas.py)

O grafo de precedências representa uma parada de coleta por loja e uma parada de entrega por pedido. Uma aresta da coleta para a entrega significa que o pedido precisa ser retirado antes de chegar ao cliente. `ordenacao_topologica()` usa os graus de entrada e uma fila para produzir uma ordem que respeita todas essas dependências. Se existir um ciclo — por exemplo, duas tarefas que dependam uma da outra — levanta `CicloNoGrafoError`.

Essa ordem resolve **o que precisa acontecer antes**, não a rota geográfica entre as paradas. A BFS pode calcular um caminho entre esquinas depois que a sequência de tarefas for definida.

## Resultados e análise experimental

O benchmark em [`comparacao.py`](comparacao.py) usa os 200 pedidos reais e 200 pares de esquinas gerados com seed 42 para cada bairro simulado. Repete cada conjunto de buscas cinco vezes e registra a mediana do tempo total. Os dados completos são salvos em [`assets/resultados_benchmark.json`](assets/resultados_benchmark.json), e [`plot_resultados.py`](plot_resultados.py) gera [`assets/bfs_vs_dfs.png`](assets/bfs_vs_dfs.png).

**Implementações comparadas:** o benchmark chama `busca_em_largura()` de `src/bfs.py` e `dfs()` de `src/buscas.py` a implementação iterativa. As duas recebem os mesmos pares de origem e destino e retornam uma `Rota`. A DFS encontra um caminho válido, mas não garante o menor número de quarteirões; o caminho depende da ordem dos vizinhos.

| Bairro | Esquinas | Algoritmo | Quarteirões por rota (média) | Minutos por rota (média) | Esquinas visitadas (média) | 200 buscas (mediana, ms) |
|---|---:|---|---:|---:|---:|---:|
| Base real | 300 | BFS | 10,77 | 30,88 | 140,1 | 26,516 |
| Base real | 300 | DFS | 129,50 | 330,78 | 156,2 | 72,007 |
| Simulado 30 × 40 | 1.200 | BFS | 22,27 | 59,51 | 543,1 | 143,137 |
| Simulado 30 × 40 | 1.200 | DFS | 481,49 | 1.314,46 | 568,7 | 228,416 |
| Simulado 45 × 60 | 2.700 | BFS | 35,81 | 100,06 | 1.362,2 | 313,621 |
| Simulado 45 × 60 | 2.700 | DFS | 1.167,23 | 3.296,45 | 1.361,4 | 618,583 |
| Simulado 60 × 80 | 4.800 | BFS | 48,16 | 135,22 | 2.391,4 | 560,967 |
| Simulado 60 × 80 | 4.800 | DFS | 1.957,54 | 5.582,19 | 2.268,3 | 1.008,708 |

O benchmark encontrou rota para os 200 pares de cada bairro. A BFS teve rotas mais curtas em número de quarteirões e, nesta base, também em minutos. A DFS visitou uma quantidade parecida de esquinas, mas a busca em profundidade encontrou rotas bem mais longas porque segue um ramo até onde consegue antes de voltar. A rota que ela encontra depende da ordem dos vizinhos; DFS garante encontrar um caminho quando ele existe, mas não o menor.

Os minutos da tabela são o peso total da rota encontrada. **Não são uma medida que a BFS minimiza.** O bairro contém ruas de 2 a 4 minutos e avenidas de 1 minuto, então uma rota com menos quarteirões pode não ser a mais rápida. Os tempos de execução foram medidos em Python 3.14.7 em Windows AMD64 e variam conforme a máquina; tamanho do caminho e esquinas visitadas são reproduzíveis com a mesma base e seed.

![Comparação de BFS e DFS por tamanho de bairro](assets/bfs_vs_dfs.png)

```bash
python comparacao.py
python plot_resultados.py
```

## Recomendação para o cliente

Se o objetivo operacional for passar por **menos quarteirões**, recomendamos BFS: ela garante o caminho com menos arestas, e o benchmark mostra que supera a DFS nesse critério. Para prometer o **menor tempo de entrega**, não basta escolher a BFS ou a DFS — seria necessário usar um algoritmo que considere os pesos das ruas, como Dijkstra. A ordenação topológica complementa a rota ao garantir que todas as coletas venham antes das entregas correspondentes.

## Divisão do trabalho

- **Enzo:** base de dados, grafo, DFS, conexidade forte e quarteirões críticos, testes dessas partes e demonstração.
- **Luan:** BFS (rota com menos quarteirões), ordenação topológica das paradas de uma rodada de entregas, benchmark com bairros de vários tamanhos, comparação BFS × DFS, gráficos, análise e recomendação.

A BFS e a ordenação topológica usam a mesma classe `Grafo` (a ordenação, para o grafo de paradas: loja antes do cliente). A BFS devolve uma `Rota`, como a `dfs`, o que deixa a comparação direta. Para o benchmark, `gerar_bairro(linhas, colunas)` gera bairros de qualquer tamanho.

## Andamento

- [x] Base de dados do bairro
- [x] Grafo em lista de adjacência
- [x] DFS, conexidade forte e quarteirões críticos
- [x] Demonstração da DFS e da conexidade forte
- [x] BFS
- [x] Ordenação topológica das paradas
- [x] Benchmark, comparação BFS × DFS e gráficos
- [x] Análise e recomendação

## Integrantes

- Enzo Lopes ([@lopes061](https://github.com/lopes061))
- Luan Vinícius ([@luannvi](https://github.com/luannvi))

## Vídeo de Apresentação

[![Apresentação de Grafos](https://img.shields.io/badge/▶_Assistir_no_YouTube-red?logo=youtube&logoColor=white&style=for-the-badge)](https://www.youtube.com/watch?v=DIKWC9ZdrVI)
