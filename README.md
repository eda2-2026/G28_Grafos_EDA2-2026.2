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
│   ├── bairro.py           # gera a base, lê o CSV, monta o grafo e desenha o mapa
│   └── buscas.py           # DFS e análise de alcance
└── testes.py               # testes de corretude
```

```bash
python testes.py            # "Todos os testes passaram." (Python 3.10+, sem bibliotecas externas)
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

## BFS

(Luan, em andamento)

## Ordenação topológica

(Luan, em andamento)

## Resultados e análise experimental

(Luan, em andamento)

## Recomendação para o cliente

(Luan, em andamento)

## Divisão do trabalho

- **Enzo:** base de dados, grafo, DFS, conexidade forte e quarteirões críticos, testes dessas partes e demonstração.
- **Luan:** BFS (rota com menos quarteirões), ordenação topológica das paradas de uma rodada de entregas, benchmark com bairros de vários tamanhos, comparação BFS × DFS, gráficos, análise e recomendação.

A BFS e a ordenação topológica usam a mesma classe `Grafo` (a ordenação, para o grafo de paradas: loja antes do cliente). A BFS devolve uma `Rota`, como a `dfs`, o que deixa a comparação direta. Para o benchmark, `gerar_bairro(linhas, colunas)` gera bairros de qualquer tamanho.

## Andamento

- [x] Base de dados do bairro
- [x] Grafo em lista de adjacência
- [x] DFS, conexidade forte e quarteirões críticos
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
