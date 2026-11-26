import csv
import heapq
from collections import deque

from bibgrafo.grafo_lista_adj_nao_dir import (
    GrafoListaAdjacenciaNaoDirecionado
)

# CAPÍTULO 1 — CONSTRUÇÃO DO MAPA

estacoes = [
    "Aurora", "Brasa", "Cinza", "Delta", "Eco",
    "Farol", "Gávea", "Hélice", "Íris", "Jade"
]

populacao = {
    "Aurora": 40000,
    "Brasa": 6000,
    "Cinza": 9000,
    "Delta": 12000,
    "Eco": 4000,
    "Farol": 2000,
    "Gávea": 15000,
    "Hélice": 8000,
    "Íris": 20000,
    "Jade": 5000
}

# ID, estação 1, estação 2, tempo, energia e risco

portais = [
    ("p1", "Aurora", "Brasa", 4, 3, 2),
    ("p2", "Aurora", "Cinza", 2, 6, 1),
    ("p3", "Brasa", "Cinza", 1, 2, 4),
    ("p4", "Brasa", "Delta", 5, 2, 3),
    ("p5", "Cinza", "Delta", 8, 3, 1),
    ("p6", "Cinza", "Eco", 3, 5, 3),
    ("p7", "Delta", "Eco", 2, 4, 2),
    ("p8", "Delta", "Farol", 6, 2, 1),
    ("p9", "Eco", "Farol", 3, 7, 5),
    ("p10", "Farol", "Gávea", 2, 3, 2),
    ("p11", "Gávea", "Hélice", 4, 2, 1),
    ("p12", "Gávea", "Íris", 3, 4, 3),
    ("p13", "Hélice", "Íris", 1, 1, 2),
    ("p14", "Íris", "Jade", 5, 6, 4),
    ("p15", "Hélice", "Jade", 7, 3, 1)
]

# Pesos do custo ponderado

PESO_TEMPO = 0.50
PESO_ENERGIA = 0.30
PESO_RISCO = 0.20

dados_portais = {}


def carregar_csv(nome_arquivo):
    """
    Lê os portais de um arquivo CSV.

    Cabeçalho esperado:
    portal,estacao_1,estacao_2,tempo,energia,risco
    """

    novos_portais = []

    with open(nome_arquivo, "r", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)

        for linha in leitor:
            novos_portais.append((
                linha["portal"],
                linha["estacao_1"],
                linha["estacao_2"],
                int(linha["tempo"]),
                int(linha["energia"]),
                int(linha["risco"])
            ))

    return novos_portais


def calcular_peso_ponderado(lista_portais):
    """
    Calcula o peso ponderado normalizando
    tempo, energia e risco.
    """

    atributos = ["tempo", "energia", "risco"]

    registros = []

    for portal in lista_portais:
        registros.append({
            "id": portal[0],
            "origem": portal[1],
            "destino": portal[2],
            "tempo": portal[3],
            "energia": portal[4],
            "risco": portal[5]
        })

    menores = {}
    maiores = {}

    for atributo in atributos:
        valores = [p[atributo] for p in registros]
        menores[atributo] = min(valores)
        maiores[atributo] = max(valores)

    for portal in registros:
        normalizados = {}

        for atributo in atributos:
            minimo = menores[atributo]
            maximo = maiores[atributo]

            if maximo == minimo:
                normalizados[atributo] = 0
            else:
                normalizados[atributo] = (
                    (portal[atributo] - minimo) / (maximo - minimo)
                )

        portal["peso_ponderado"] = (
            normalizados["tempo"] * PESO_TEMPO
            + normalizados["energia"] * PESO_ENERGIA
            + normalizados["risco"] * PESO_RISCO
        )

    return registros


def construir_grafo(lista_portais=None):
    """
    Constrói o grafo usando a biblioteca bibgrafo.
    O peso principal escolhido é o ponderado.
    """

    global mapa, dados_portais

    if lista_portais is None:
        lista_portais = portais

    dados = calcular_peso_ponderado(lista_portais)

    mapa = GrafoListaAdjacenciaNaoDirecionado()
    dados_portais = {}

    for estacao in estacoes:
        mapa.adiciona_vertice(estacao)

    for portal in dados:
        origem = portal["origem"]
        destino = portal["destino"]

        peso = round(portal["peso_ponderado"], 4)

        mapa.adiciona_aresta(
            portal["id"],
            origem,
            destino,
            peso
        )

        dados_portais[portal["id"]] = portal

    return mapa

# FUNÇÕES AUXILIARES DO GRAFO

def buscar_dados_aresta(aresta):
    """Retorna os dados complementares de uma aresta."""

    return dados_portais[aresta.rotulo]


def vizinhos(mapa, estacao):
    """Retorna as estações diretamente conectadas."""

    if estacao not in estacoes:
        return []

    resultado = []

    for aresta in mapa.arestas.values():
        origem = aresta.v1.rotulo
        destino = aresta.v2.rotulo

        if origem == estacao:
            resultado.append(destino)

        elif destino == estacao:
            resultado.append(origem)

    return sorted(resultado)


def grau(mapa, estacao):
    """Retorna a quantidade de portais de uma estação."""

    return len(vizinhos(mapa, estacao))


def alcancaveis(mapa, origem):
    """
    Retorna todas as estações que podem ser alcançadas
    a partir da estação informada.
    """

    if origem not in estacoes:
        return []

    visitados = {origem}
    fila = deque([origem])

    while fila:
        atual = fila.popleft()

        for vizinho in vizinhos(mapa, atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)

    visitados.remove(origem)

    return sorted(visitados)


# DESAFIO DO CAPÍTULO 2

def alcancaveis_em(mapa, origem, k):
    """
    Retorna as estações que estão a até k saltos
    da estação de origem.
    """

    if origem not in estacoes or k < 0:
        return {}

    distancias = {origem: 0}
    fila = deque([origem])

    while fila:
        atual = fila.popleft()

        if distancias[atual] >= k:
            continue

        for vizinho in vizinhos(mapa, atual):
            if vizinho not in distancias:
                distancias[vizinho] = distancias[atual] + 1
                fila.append(vizinho)

    return {
        estacao: distancia
        for estacao, distancia in distancias.items()
        if estacao != origem
    }


# FUNÇÕES AUXILIARES PARA AS ROTAS

def encontrar_aresta(mapa, origem, destino):
    """Localiza a aresta entre duas estações."""

    for aresta in mapa.arestas.values():
        v1 = aresta.v1.rotulo
        v2 = aresta.v2.rotulo

        if (
            (v1 == origem and v2 == destino)
            or (v1 == destino and v2 == origem)
        ):
            return aresta

    return None


def calcular_totais(mapa, caminho):
    """Calcula os totais de tempo, energia e risco."""

    totais = {
        "tempo": 0,
        "energia": 0,
        "risco": 0,
        "ponderado": 0
    }

    for i in range(len(caminho) - 1):
        origem = caminho[i]
        destino = caminho[i + 1]

        aresta = encontrar_aresta(mapa, origem, destino)

        if aresta is not None:
            portal = buscar_dados_aresta(aresta)

            totais["tempo"] += portal["tempo"]
            totais["energia"] += portal["energia"]
            totais["risco"] += portal["risco"]
            totais["ponderado"] += portal["peso_ponderado"]

    return totais


def mostrar_rota(mapa, caminho, criterio):
    """Mostra o caminho e os custos encontrados."""

    if not caminho:
        print("Não existe rota entre essas estações.")
        return

    totais = calcular_totais(mapa, caminho)

    unidades = {
        "tempo": "horas",
        "energia": "células",
        "risco": "pontos de risco",
        "ponderado": "pontos"
    }

    print(
        " > ".join(caminho),
        "| saltos:", len(caminho) - 1,
        "| total:", round(totais[criterio], 4),
        unidades[criterio]
    )

    print("Tempo:", totais["tempo"], "horas")
    print("Energia:", totais["energia"], "células")
    print("Risco:", totais["risco"])
    print("Custo ponderado:", round(totais["ponderado"], 4))


# CAPÍTULO 3 — BUSCA DE ROTAS

def rota_menor_saltos(mapa, origem, destino):
    """
    Busca em largura (BFS).
    Encontra o caminho com a menor quantidade de saltos.
    """

    if origem not in estacoes or destino not in estacoes:
        return []

    fila = deque([[origem]])
    visitados = {origem}

    while fila:
        caminho = fila.popleft()
        atual = caminho[-1]

        if atual == destino:
            return caminho

        for vizinho in vizinhos(mapa, atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(caminho + [vizinho])

    return []


def dijkstra(mapa, origem, destino, criterio):
    """
    Encontra o caminho de menor custo total.

    Critérios:
    tempo, energia, risco ou ponderado.
    """

    if criterio not in ["tempo", "energia", "risco", "ponderado"]:
        print("Critério inválido.")
        return []

    if origem not in estacoes or destino not in estacoes:
        return []

    distancias = {
        estacao: float("inf")
        for estacao in estacoes
    }

    anteriores = {}

    distancias[origem] = 0

    fila = [(0, origem)]

    while fila:
        custo_atual, atual = heapq.heappop(fila)

        if custo_atual > distancias[atual]:
            continue

        if atual == destino:
            break

        for vizinho in vizinhos(mapa, atual):
            aresta = encontrar_aresta(mapa, atual, vizinho)

            if aresta is None:
                continue

            portal = buscar_dados_aresta(aresta)

            if criterio == "ponderado":
                peso = portal["peso_ponderado"]
            else:
                peso = portal[criterio]

            novo_custo = custo_atual + peso

            if novo_custo < distancias[vizinho]:
                distancias[vizinho] = novo_custo
                anteriores[vizinho] = atual

                heapq.heappush(
                    fila,
                    (novo_custo, vizinho)
                )

    if distancias[destino] == float("inf"):
        return []

    caminho = []
    atual = destino

    while atual != origem:
        caminho.append(atual)
        atual = anteriores[atual]

    caminho.append(origem)
    caminho.reverse()

    return caminho

# CAPÍTULO 3 — INTERAÇÃO COM O USUÁRIO

def escolher_estacao(mensagem):

    print("\nEstações disponíveis:")

    for i, estacao in enumerate(estacoes, start=1):
        print(f"{i} - {estacao}")

    while True:
        escolha = input(mensagem).strip()

        if escolha.isdigit():
            numero = int(escolha)

            if 1 <= numero <= len(estacoes):
                return estacoes[numero - 1]

        for estacao in estacoes:
            if escolha.casefold() == estacao.casefold():
                return estacao

        print("Estação inválida. Escolha novamente.")


def escolher_criterio():

    print("\nEscolha o critério para encontrar a melhor rota:")
    print("1 - Menor tempo")
    print("2 - Menor consumo de energia")
    print("3 - Menor risco")
    print("4 - Menor custo ponderado")

    criterios = {
        "1": "tempo",
        "2": "energia",
        "3": "risco",
        "4": "ponderado"
    }

    while True:
        opcao = input("\nDigite sua opção: ").strip()

        if opcao in criterios:
            return criterios[opcao]

        print("Opção inválida. Digite um número de 1 a 4.")

# EXECUÇÃO DO PROJETO

def executar_projeto():

    construir_grafo()

    print("=" * 60)
    print("NAVEGADOR DA CONSTELAÇÃO ÍRIS")
    print("=" * 60)

    # CAPÍTULO 1

    print("\nCAPÍTULO 1 — CONSTRUÇÃO DO MAPA")

    print("Quantidade de estações:", len(estacoes))
    print("Quantidade de portais:", len(mapa.arestas))

    print("\nRepresentação do grafo pela bibgrafo:")
    print(mapa)

    # CAPÍTULO 2

    print("\nCAPÍTULO 2 — CONHECENDO A REDE")

    print("\nEstação | Vizinhas | Grau")

    for estacao in estacoes:
        print(
            estacao, "|",
            ", ".join(vizinhos(mapa, estacao)), "|",
            grau(mapa, estacao)
        )

    print("\nEstações alcançáveis a partir de Aurora:")
    print(alcancaveis(mapa, "Aurora"))

    print("\nEstações a até 2 saltos de Aurora:")
    print(alcancaveis_em(mapa, "Aurora", 2))

    # CAPÍTULO 3

    print("\nCAPÍTULO 3 — BUSCA DE ROTAS")

    origem = escolher_estacao(
        "\nDigite o número ou nome da estação de origem: "
    )

    destino = escolher_estacao(
        "\nDigite o número ou nome da estação de destino: "
    )

    if origem == destino:
        print("\nA origem e o destino são iguais.")
        print("Não é necessário calcular uma rota.")
        return

    criterio = escolher_criterio()

    print("\nCalculando a melhor rota...")

    caminho = dijkstra(mapa, origem, destino, criterio)

    print("\nRESULTADO DA BUSCA")

    mostrar_rota(mapa, caminho, criterio)

# INÍCIO DO PROGRAMA

if __name__ == "__main__":
    executar_projeto()