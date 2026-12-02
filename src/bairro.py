"""O bairro atendido pela empresa de entregas: geração da base simulada.

O bairro é uma grade de ruas. Cada esquina é um vértice e cada quarteirão
(o trecho de rua entre duas esquinas vizinhas) é uma aresta com o tempo de
moto em minutos.

Regras da simulação (seed 42, sempre o mesmo bairro):
  - avenidas nas bordas e no meio do bairro: 1 min por quarteirão, mão dupla,
    nunca interditadas;
  - ruas comuns: 2 a 4 min por quarteirão; 25% são de mão única e 6% estão
    interditadas por obra;
  - 3 lojas parceiras e 200 pedidos de um dia, com cliente numa esquina
    sorteada.
"""
import csv
import random
from pathlib import Path

from src.grafo import Grafo

PASTA_DADOS = Path(__file__).resolve().parent.parent / "dados"

SEED = 42
LINHAS = 15
COLUNAS = 20
TEMPO_AVENIDA = 1
TEMPOS_RUA = (2, 3, 3, 4)          # minutos por quarteirão numa rua comum
CHANCE_MAO_UNICA = 0.25
CHANCE_OBRA = 0.06
NUM_PEDIDOS = 200

LOJAS = {                          # nome -> esquina (linha, coluna)
    "Farmácia Bem Estar": (3, 4),
    "Pizzaria Forno a Lenha": (9, 15),
    "Mercado Bom Preço": (12, 6),
}


def id_esquina(linha, coluna):
    """'03-05' = cruzamento da linha 3 com a coluna 5 da grade."""
    return f"{linha:02d}-{coluna:02d}"


def _linhas_de_avenida(total):
    """Bordas e meio da grade."""
    return {0, total // 2, total - 1}


def _nome_horizontal(linha, linhas):
    avenidas = {0: "Av. Norte", linhas // 2: "Av. Central", linhas - 1: "Av. Sul"}
    return avenidas.get(linha, f"Rua {linha}")


def _nome_vertical(coluna, colunas):
    avenidas = {0: "Av. Oeste", colunas // 2: "Av. das Flores", colunas - 1: "Av. Leste"}
    return avenidas.get(coluna, f"Travessa {coluna}")


def gerar_bairro(linhas=LINHAS, colunas=COLUNAS, seed=SEED):
    """Gera as esquinas e os quarteirões de um bairro em grade.

    Devolve (esquinas, ruas):
      esquinas: lista de dicts {id, linha, coluna, nome}
      ruas: lista de dicts {origem, destino, tempo_min, via, tipo, mao, situacao}
        mao = 'dupla' ou 'unica' (só de origem para destino);
        situacao = 'livre' ou 'obra' (interditada).
    Aceita qualquer tamanho, para gerar bairros maiores nas medições de desempenho.
    """
    rnd = random.Random(seed)
    av_h = _linhas_de_avenida(linhas)
    av_v = _linhas_de_avenida(colunas)

    esquinas = []
    for l in range(linhas):
        for c in range(colunas):
            nome = f"{_nome_horizontal(l, linhas)} x {_nome_vertical(c, colunas)}"
            esquinas.append({"id": id_esquina(l, c), "linha": l, "coluna": c, "nome": nome})

    ruas = []

    def quarteirao(a, b, avenida, via):
        if avenida:
            ruas.append({"origem": a, "destino": b, "tempo_min": TEMPO_AVENIDA, "via": via,
                         "tipo": "avenida", "mao": "dupla", "situacao": "livre"})
            return
        tempo = rnd.choice(TEMPOS_RUA)
        mao = "unica" if rnd.random() < CHANCE_MAO_UNICA else "dupla"
        if mao == "unica" and rnd.random() < 0.5:      # sentido sorteado
            a, b = b, a
        situacao = "obra" if rnd.random() < CHANCE_OBRA else "livre"
        ruas.append({"origem": a, "destino": b, "tempo_min": tempo, "via": via,
                     "tipo": "rua", "mao": mao, "situacao": situacao})

    for l in range(linhas):
        for c in range(colunas):
            if c + 1 < colunas:     # quarteirão para a direita (rua horizontal)
                quarteirao(id_esquina(l, c), id_esquina(l, c + 1), l in av_h,
                           _nome_horizontal(l, linhas))
            if l + 1 < linhas:      # quarteirão para baixo (rua vertical)
                quarteirao(id_esquina(l, c), id_esquina(l + 1, c), c in av_v,
                           _nome_vertical(c, colunas))
    return esquinas, ruas


def gerar_pedidos(esquinas, quantidade=NUM_PEDIDOS, seed=SEED):
    """Pedidos de um dia (10:00 às 22:00): loja de origem e esquina do cliente."""
    rnd = random.Random(seed + 1)
    lojas = list(LOJAS.items())
    ids_lojas = {id_esquina(*pos) for _, pos in lojas}
    clientes = [e["id"] for e in esquinas if e["id"] not in ids_lojas]
    minutos = sorted(rnd.randrange(10 * 60, 22 * 60) for _ in range(quantidade))
    pedidos = []
    for i, m in enumerate(minutos, start=1):
        loja, pos = rnd.choice(lojas)
        pedidos.append({"id": i, "horario": f"{m // 60:02d}:{m % 60:02d}", "loja": loja,
                        "origem": id_esquina(*pos), "destino": rnd.choice(clientes)})
    return pedidos


# ----------------------------------------------------------------------
# Do CSV para o grafo
# ----------------------------------------------------------------------
def montar_grafo(esquinas, ruas, com_obras=False):
    """Monta o grafo dirigido: esquina = vértice, quarteirão = aresta (peso = minutos).

    Mão dupla vira ida e volta; mão única, só origem -> destino. Quarteirão em
    obra fica de fora (a não ser com com_obras=True).
    """
    g = Grafo()
    for e in esquinas:
        g.adicionar_vertice(e["id"], (int(e["linha"]), int(e["coluna"])), e["nome"])
    for r in ruas:
        if r["situacao"] == "obra" and not com_obras:
            continue
        tempo = int(r["tempo_min"])
        if r["mao"] == "dupla":
            g.adicionar_via_dupla(r["origem"], r["destino"], tempo)
        else:
            g.adicionar_aresta(r["origem"], r["destino"], tempo)
    return g


def quarteiroes_abertos(ruas):
    """Bloqueios possíveis: cada quarteirão de rua comum hoje livre.

    Devolve {(via, origem, destino): [arestas que somem se ele fechar]}.
    Avenidas ficam de fora: a prefeitura não fecha avenida inteira.
    """
    bloqueios = {}
    for r in ruas:
        if r["tipo"] != "rua" or r["situacao"] != "livre":
            continue
        arestas = [(r["origem"], r["destino"])]
        if r["mao"] == "dupla":
            arestas.append((r["destino"], r["origem"]))
        bloqueios[(r["via"], r["origem"], r["destino"])] = arestas
    return bloqueios


def _ler_csv(nome, pasta):
    with open(Path(pasta) / nome, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def carregar_base(pasta=PASTA_DADOS):
    """Lê esquinas.csv e ruas.csv. Devolve (esquinas, ruas) como listas de dicts."""
    return _ler_csv("esquinas.csv", pasta), _ler_csv("ruas.csv", pasta)


def carregar_bairro(pasta=PASTA_DADOS, com_obras=False):
    """O bairro da base de dados, pronto para os algoritmos."""
    return montar_grafo(*carregar_base(pasta), com_obras=com_obras)


def carregar_pedidos(pasta=PASTA_DADOS):
    return _ler_csv("pedidos.csv", pasta)


# ----------------------------------------------------------------------
# Desenho do mapa no terminal
# ----------------------------------------------------------------------
LEGENDA = ("Legenda: ═ ║ avenida   ─ │ rua   > < v ^ mão única   ╳ obra\n"
           "         ● rota   ○ esquina explorada   · esquina não explorada   "
           "L loja   C cliente   ! marcada")


def desenhar_mapa(esquinas, ruas, caminho=(), explorados=(), marcados=(),
                  origem=None, destino=None, lojas=()):
    """Desenha o bairro em texto. Cada esquina é um símbolo e cada quarteirão,
    o traço entre duas esquinas. Devolve a string (quem chama imprime)."""
    pos = {e["id"]: (int(e["linha"]), int(e["coluna"])) for e in esquinas}
    linhas = max(p[0] for p in pos.values()) + 1
    colunas = max(p[1] for p in pos.values()) + 1
    caminho, explorados, marcados, lojas = set(caminho), set(explorados), set(marcados), set(lojas)

    horiz, vert = {}, {}
    for r in ruas:
        (l1, c1), (l2, c2) = pos[r["origem"]], pos[r["destino"]]
        if r["situacao"] == "obra":
            traco = " ╳ " if l1 == l2 else "╳"
        elif r["tipo"] == "avenida":
            traco = "═══" if l1 == l2 else "║"
        elif r["mao"] == "dupla":
            traco = "───" if l1 == l2 else "│"
        elif l1 == l2:
            traco = "──>" if c2 > c1 else "<──"
        else:
            traco = "v" if l2 > l1 else "^"
        if l1 == l2:
            horiz[(l1, min(c1, c2))] = traco
        else:
            vert[(min(l1, l2), c1)] = traco

    def simbolo(v):
        if v == origem or v in lojas:
            return "L"
        if v == destino:
            return "C"
        if v in marcados:
            return "!"
        if v in caminho:
            return "●"
        if v in explorados:
            return "○"
        return "·"

    saida = []
    for l in range(linhas):
        texto = ""
        for c in range(colunas):
            texto += simbolo(id_esquina(l, c))
            if c + 1 < colunas:
                texto += horiz.get((l, c), "   ")
        saida.append("  " + texto)
        if l + 1 < linhas:
            saida.append("  " + "".join(vert.get((l, c), " ") + "   " for c in range(colunas)).rstrip())
    return "\n".join(saida)
