import csv
import heapq
import os
from collections import deque
from bibgrafo.grafo_lista_adj_nao_dir import GrafoListaAdjacenciaNaoDirecionado

# DADOS INICIAIS
estacoes = ["Aurora", "Brasa", "Cinza", "Delta", "Eco", "Farol",
            "Gávea", "Hélice", "Íris", "Jade"]

populacao = {
    "Aurora": 40000, "Brasa": 6000, "Cinza": 9000, "Delta": 12000,
    "Eco": 4000, "Farol": 2000, "Gávea": 15000, "Hélice": 8000,
    "Íris": 20000, "Jade": 5000
}

# ID, estação 1, estação 2, tempo, energia, risco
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

PESO_TEMPO = 0.50
PESO_ENERGIA = 0.30
PESO_RISCO = 0.20
ARQUIVO_CSV = "portais.csv"

# T1: p9 funciona somente de Eco para Farol.
# Os outros portais funcionam nos dois sentidos.
direcoes = {"p9": ("Eco", "Farol")}
dados_portais = {}
mapa = None


# CAPÍTULO 1 — CONSTRUÇÃO DO MAPA

def carregar_csv(nome_arquivo):
    """Lê portais de um CSV e suas direções, quando houver."""
    novos_portais = []
    novas_direcoes = {}

    with open(nome_arquivo, "r", encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha in leitor:
            codigo = linha["portal"].strip()
            origem = linha["estacao_1"].strip()
            destino = linha["estacao_2"].strip()
            novos_portais.append((
                codigo, origem, destino,
                int(linha["tempo"]), int(linha["energia"]), int(linha["risco"])
            ))
            sentido = linha.get("sentido", "dois sentidos").strip().lower()
            if sentido in ("unidirecional", "um sentido"):
                novas_direcoes[codigo] = (origem, destino)

    return novos_portais, novas_direcoes


def salvar_csv():
    """Salva as alterações do mapa para a próxima execução."""
    with open(ARQUIVO_CSV, "w", encoding="utf-8", newline="") as arquivo:
        campos = ["portal", "estacao_1", "estacao_2",
                  "tempo", "energia", "risco", "sentido"]
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()

        for codigo, origem, destino, tempo, energia, risco in portais:
            sentido = "unidirecional" if codigo in direcoes else "dois sentidos"
            escritor.writerow({
                "portal": codigo, "estacao_1": origem, "estacao_2": destino,
                "tempo": tempo, "energia": energia, "risco": risco,
                "sentido": sentido
            })


# ALTERAÇÃO: permite que a pessoa usuária personalize a importância dos critérios.
def configurar_pesos():
    """Lê pesos em porcentagem, valida a soma e atualiza os pesos globais."""
    global PESO_TEMPO, PESO_ENERGIA, PESO_RISCO

    print("\nCONFIGURAÇÃO DOS PESOS (a soma deve ser 100)")
    while True:
        try:
            tempo = float(input("Peso do tempo (0 a 100): ").replace(",", "."))
            energia = float(input("Peso da energia (0 a 100): ").replace(",", "."))
            risco = float(input("Peso do risco (0 a 100): ").replace(",", "."))
        except ValueError:
            print("Digite apenas números. Tente novamente.")
            continue

        if any(peso < 0 or peso > 100 for peso in (tempo, energia, risco)):
            print("Cada peso deve estar entre 0 e 100.")
            continue
        if round(tempo + energia + risco, 6) != 100:
            print("A soma dos pesos precisa ser exatamente 100. Tente novamente.")
            continue

        PESO_TEMPO = tempo / 100
        PESO_ENERGIA = energia / 100
        PESO_RISCO = risco / 100
        print("\nPesos atualizados com sucesso!")
        exibir_pesos()
        return


def exibir_pesos():
    print("Tempo:", round(PESO_TEMPO * 100, 2), "% |",
          "Energia:", round(PESO_ENERGIA * 100, 2), "% |",
          "Risco:", round(PESO_RISCO * 100, 2), "%")


def calcular_peso_ponderado(lista_portais):
    """Normaliza tempo, energia e risco e calcula o peso combinado."""
    if not lista_portais:
        return []

    registros = []
    for p in lista_portais:
        registros.append({
            "id": p[0], "origem": p[1], "destino": p[2],
            "tempo": p[3], "energia": p[4], "risco": p[5]
        })

    atributos = ["tempo", "energia", "risco"]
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
    """Constrói o grafo da bibgrafo e guarda os dados de cada portal."""
    global mapa, dados_portais

    if lista_portais is None:
        lista_portais = portais

    mapa = GrafoListaAdjacenciaNaoDirecionado()
    dados_portais = {}

    for estacao in estacoes:
        mapa.adiciona_vertice(estacao)

    for portal in calcular_peso_ponderado(lista_portais):
        mapa.adiciona_aresta(
            portal["id"], portal["origem"], portal["destino"],
            round(portal["peso_ponderado"], 4)
        )
        dados_portais[portal["id"]] = portal

    return mapa


def buscar_dados_aresta(aresta):
    return dados_portais[aresta.rotulo]


def encontrar_aresta(mapa_atual, origem, destino):
    for aresta in mapa_atual.arestas.values():
        a = aresta.v1.rotulo
        b = aresta.v2.rotulo
        if (a == origem and b == destino) or (a == destino and b == origem):
            return aresta
    return None


# CAPÍTULO 2 — CONHECENDO A REDE

def vizinhos(mapa_atual, estacao):
    """Retorna vizinhos para os quais a estação pode efetivamente viajar."""
    if estacao not in estacoes:
        return []

    resultado = []
    for aresta in mapa_atual.arestas.values():
        origem = aresta.v1.rotulo
        destino = aresta.v2.rotulo
        codigo = aresta.rotulo

        if codigo in direcoes:
            inicio, fim = direcoes[codigo]
            if estacao == inicio:
                resultado.append(fim)
        elif origem == estacao:
            resultado.append(destino)
        elif destino == estacao:
            resultado.append(origem)

    return sorted(set(resultado))


def grau(mapa_atual, estacao):
    """Conta os portais físicos ligados à estação, sem depender do sentido."""
    if estacao not in estacoes:
        return 0

    quantidade = 0
    for aresta in mapa_atual.arestas.values():
        if aresta.v1.rotulo == estacao or aresta.v2.rotulo == estacao:
            quantidade += 1
    return quantidade


def alcancaveis(mapa_atual, origem):
    if origem not in estacoes:
        return []

    visitados = {origem}
    fila = deque([origem])

    while fila:
        atual = fila.popleft()
        for vizinho in vizinhos(mapa_atual, atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)

    visitados.remove(origem)
    return sorted(visitados)


def alcancaveis_em(mapa_atual, origem, k):
    if origem not in estacoes or k < 0:
        return {}

    distancias = {origem: 0}
    fila = deque([origem])

    while fila:
        atual = fila.popleft()
        if distancias[atual] >= k:
            continue

        for vizinho in vizinhos(mapa_atual, atual):
            if vizinho not in distancias:
                distancias[vizinho] = distancias[atual] + 1
                fila.append(vizinho)

    return {
        estacao: distancia
        for estacao, distancia in distancias.items()
        if estacao != origem
    }


# CAPÍTULO 3 — ROTAS

def calcular_totais(mapa_atual, caminho):
    totais = {"tempo": 0, "energia": 0, "risco": 0, "ponderado": 0}

    for i in range(len(caminho) - 1):
        aresta = encontrar_aresta(mapa_atual, caminho[i], caminho[i + 1])
        if aresta is not None:
            portal = buscar_dados_aresta(aresta)
            for atributo in totais:
                totais[atributo] += portal[
                    "peso_ponderado" if atributo == "ponderado" else atributo
                ]

    return totais


def mostrar_rota(mapa_atual, caminho, criterio):
    if not caminho:
        print("Não existe rota entre essas estações.")
        return

    totais = calcular_totais(mapa_atual, caminho)
    unidades = {
        "tempo": "horas", "energia": "células",
        "risco": "pontos de risco", "ponderado": "pontos"
    }

    print(" > ".join(caminho), "| saltos:", len(caminho) - 1,
          "| total:", round(totais[criterio], 4), unidades[criterio])
    print("Tempo:", totais["tempo"], "horas")
    print("Energia:", totais["energia"], "células")
    print("Risco:", totais["risco"])
    print("Custo ponderado:", round(totais["ponderado"], 4))


def rota_menor_saltos(mapa_atual, origem, destino):
    if origem not in estacoes or destino not in estacoes:
        return []

    fila = deque([[origem]])
    visitados = {origem}

    while fila:
        caminho = fila.popleft()
        atual = caminho[-1]
        if atual == destino:
            return caminho

        for vizinho in vizinhos(mapa_atual, atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(caminho + [vizinho])

    return []


def dijkstra(mapa_atual, origem, destino, criterio):
    criterios = ["tempo", "energia", "risco", "ponderado"]
    if criterio not in criterios:
        print("Critério inválido.")
        return []
    if origem not in estacoes or destino not in estacoes:
        return []

    distancias = {estacao: float("inf") for estacao in estacoes}
    anteriores = {}
    distancias[origem] = 0
    fila = [(0, origem)]

    while fila:
        custo_atual, atual = heapq.heappop(fila)
        if custo_atual > distancias[atual]:
            continue
        if atual == destino:
            break

        for vizinho in vizinhos(mapa_atual, atual):
            aresta = encontrar_aresta(mapa_atual, atual, vizinho)
            if aresta is None:
                continue

            portal = buscar_dados_aresta(aresta)
            peso = portal[
                "peso_ponderado" if criterio == "ponderado" else criterio
            ]
            novo_custo = custo_atual + peso

            if novo_custo < distancias[vizinho]:
                distancias[vizinho] = novo_custo
                anteriores[vizinho] = atual
                heapq.heappush(fila, (novo_custo, vizinho))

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


def escolher_estacao(mensagem):
    print("\nEstações disponíveis:")
    for i, estacao in enumerate(estacoes, start=1):
        print(i, "-", estacao)

    while True:
        escolha = input(mensagem).strip()
        if escolha.isdigit():
            numero = int(escolha)
            if 1 <= numero <= len(estacoes):
                return estacoes[numero - 1]

        for estacao in estacoes:
            if escolha.casefold() == estacao.casefold():
                return estacao

        print("Estação inválida. Tente novamente.")


def escolher_criterio():
    print("\nEscolha o critério:")
    print("1 - Menor tempo")
    print("2 - Menor consumo de energia")
    print("3 - Menor risco")
    print("4 - Menor custo ponderado")
    criterios = {"1": "tempo", "2": "energia", "3": "risco", "4": "ponderado"}

    while True:
        opcao = input("Digite sua opção: ").strip()
        if opcao in criterios:
            return criterios[opcao]
        print("Opção inválida. Digite de 1 a 4.")


# CAPÍTULO 4 — PORTAIS CRÍTICOS

def isoladas_se_cair(mapa_atual, portal):
    """
    Retorna quem deixa de conseguir chegar a Aurora se o portal cair.
    A busca reversa respeita portais de sentido único.
    """
    codigos = [aresta.rotulo for aresta in mapa_atual.arestas.values()]
    if portal not in codigos:
        return []

    visitados = {"Aurora"}
    fila = deque(["Aurora"])

    while fila:
        atual = fila.popleft()

        for aresta in mapa_atual.arestas.values():
            if aresta.rotulo == portal:
                continue

            origem = aresta.v1.rotulo
            destino = aresta.v2.rotulo
            codigo = aresta.rotulo

            if codigo in direcoes:
                inicio, fim = direcoes[codigo]
                if fim == atual:
                    anterior = inicio
                else:
                    continue
            elif origem == atual:
                anterior = destino
            elif destino == atual:
                anterior = origem
            else:
                continue

            if anterior not in visitados:
                visitados.add(anterior)
                fila.append(anterior)

    return [estacao for estacao in estacoes if estacao not in visitados]


def habitantes_das_estacoes(lista_estacoes):
    total = 0
    desconhecidas = []
    for estacao in lista_estacoes:
        if estacao in populacao:
            total += populacao[estacao]
        else:
            desconhecidas.append(estacao)
    return total, desconhecidas


def mostrar_analise_portais(mapa_atual):
    print("\nCAPÍTULO 4 — PORTAIS CRÍTICOS")
    print("Portal | Estações isoladas de Aurora | Habitantes isolados")

    for aresta in mapa_atual.arestas.values():
        isoladas = isoladas_se_cair(mapa_atual, aresta.rotulo)
        total, desconhecidas = habitantes_das_estacoes(isoladas)
        nomes = ", ".join(isoladas) if isoladas else "Nenhuma"
        valor = str(total)
        if desconhecidas:
            valor += " + população não cadastrada: " + ", ".join(desconhecidas)
        print(aresta.rotulo, "|", nomes, "|", valor)


def listar_portais_criticos(mapa_atual):
    encontrados = []
    for aresta in mapa_atual.arestas.values():
        if isoladas_se_cair(mapa_atual, aresta.rotulo):
            encontrados.append(aresta.rotulo)

    print("\nPORTAIS CRÍTICOS")
    if encontrados:
        for codigo in encontrados:
            print("ALERTA:", codigo, "é crítico.")
    else:
        print("Nenhum portal crítico foi encontrado.")
    return encontrados


def consultar_queda_portal(mapa_atual):
    codigo = input("\nDigite o código do portal: ").strip()
    codigos = [aresta.rotulo for aresta in mapa_atual.arestas.values()]

    if codigo not in codigos:
        print("Portal não encontrado. Confira o código e tente novamente.")
        return

    isoladas = isoladas_se_cair(mapa_atual, codigo)
    if not isoladas:
        print("A queda desse portal não impede outras estações de chegar a Aurora.")
        return

    total, desconhecidas = habitantes_das_estacoes(isoladas)
    print("\nALERTA DE FALHA")
    print("Portal:", codigo)
    print("Estações isoladas:", ", ".join(isoladas))
    print("Habitantes cadastrados afetados:", total)
    if desconhecidas:
        print("População ainda não cadastrada:", ", ".join(desconhecidas))


def mostrar_ranking_estacoes(mapa_atual):
    ranking = [(estacao, grau(mapa_atual, estacao)) for estacao in estacoes]
    ranking.sort(key=lambda item: (-item[1], item[0]))

    print("\nRANKING DE ESTAÇÕES MAIS CONECTADAS")
    print("Estação | Quantidade de portais")
    for estacao, quantidade in ranking:
        print(estacao, "|", quantidade)


# DESAFIO DO CAPÍTULO 4 — KRUSKAL

def rede_minima_emergencia(mapa_atual):
    """
    Kruskal: seleciona os portais com menor energia.
    Aqui cada portal é considerado uma ligação física para a rede de emergência.
    """
    pai = {estacao: estacao for estacao in estacoes}
    altura = {estacao: 0 for estacao in estacoes}

    def encontrar(estacao):
        if pai[estacao] != estacao:
            pai[estacao] = encontrar(pai[estacao])
        return pai[estacao]

    def unir(a, b):
        raiz_a = encontrar(a)
        raiz_b = encontrar(b)
        if raiz_a == raiz_b:
            return False
        if altura[raiz_a] < altura[raiz_b]:
            pai[raiz_a] = raiz_b
        elif altura[raiz_a] > altura[raiz_b]:
            pai[raiz_b] = raiz_a
        else:
            pai[raiz_b] = raiz_a
            altura[raiz_a] += 1
        return True

    arestas = []
    for aresta in mapa_atual.arestas.values():
        dados = buscar_dados_aresta(aresta)
        arestas.append((
            dados["energia"], aresta.rotulo,
            aresta.v1.rotulo, aresta.v2.rotulo
        ))

    arestas.sort()
    escolhidos = []
    total = 0

    for energia, codigo, origem, destino in arestas:
        if unir(origem, destino):
            escolhidos.append(codigo)
            total += energia

    print("\nREDE MÍNIMA DE EMERGÊNCIA")
    print("Portais escolhidos:", ", ".join(escolhidos))
    print("Consumo total:", total, "células")
    if len(escolhidos) != len(estacoes) - 1:
        print("Atenção: não foi possível conectar todas as estações.")
    return escolhidos, total


# CAPÍTULO 5 — PRODUTO SENTINELA ÍRIS

def atualizar_mapa():
    """Adiciona ou fecha portais sem editar o código."""

    global portais

    print("\nATUALIZAR MAPA")
    print("1 - Adicionar portal")
    print("2 - Fechar portal")
    opcao = input("Escolha uma opção: ").strip()

    if opcao == "1":
        codigo = input("Código do novo portal: ").strip()
        if not codigo or any(p[0] == codigo for p in portais):
            print("Código vazio ou já utilizado.")
            return

        origem = input("Estação de origem: ").strip()
        destino = input("Estação de destino: ").strip()
        if not origem or not destino or origem.casefold() == destino.casefold():
            print("Informe duas estações diferentes.")
            return

        for nome in (origem, destino):
            if nome not in estacoes:
                confirmar = input(
                    nome + " ainda não existe. Deseja cadastrá-la? (s/n): "
                ).strip().lower()
                if confirmar != "s":
                    print("Operação cancelada.")
                    return
                estacoes.append(nome)

        try:
            tempo = int(input("Tempo em horas: "))
            energia = int(input("Energia em células: "))
            risco = int(input("Risco de 1 a 5: "))
        except ValueError:
            print("Digite valores numéricos válidos.")
            return

        if tempo <= 0 or energia <= 0 or risco < 1 or risco > 5:
            print("Valores inválidos. Tempo e energia devem ser positivos; risco de 1 a 5.")
            return

        portais.append((codigo, origem, destino, tempo, energia, risco))
        dois_sentidos = input("Funciona nos dois sentidos? (s/n): ").strip().lower()
        if dois_sentidos != "s":
            direcoes[codigo] = (origem, destino)
        elif codigo in direcoes:
            del direcoes[codigo]

        construir_grafo()
        salvar_csv()
        print("Portal adicionado. O mapa foi atualizado e salvo.")

    elif opcao == "2":
        codigo = input("Código do portal que será fechado: ").strip()
        novos = [p for p in portais if p[0] != codigo]
        if len(novos) == len(portais):
            print("Portal não encontrado.")
            return

        portais = novos
        if codigo in direcoes:
            del direcoes[codigo]
        construir_grafo()
        salvar_csv()
        print("Portal fechado. O mapa foi atualizado e salvo.")
    else:
        print("Opção inválida.")


def executar_navegador():
    """Menu do produto escolhido para a Conselheira Lira."""
    while True:
        print("\\n" + "=" * 55)
        print("                 SENTINELA ÍRIS")
        print("        Sistema de monitoramento de portais")
        print("=" * 55)
        print("1 - Listar portais críticos")
        print("2 - Consultar a queda de um portal")
        print("3 - Ver ranking das estações")
        print("4 - Atualizar o mapa")
        print("5 - Alterar pesos dos critérios")
        print("0 - Sair")

        opcao = input("\\nDigite sua opção: ").strip()
        if opcao == "1":
            listar_portais_criticos(mapa)
        elif opcao == "2":
            consultar_queda_portal(mapa)
        elif opcao == "3":
            mostrar_ranking_estacoes(mapa)
        elif opcao == "4":
            atualizar_mapa()
        elif opcao == "5":
            # ALTERAÇÃO: ao mudar os pesos, reconstrói o grafo com os novos custos.
            configurar_pesos()
            construir_grafo()
            print("Custos ponderados recalculados com os novos pesos.")
        elif opcao == "0":
            print("\\nEncerrando o Sentinela Íris. Até mais!")
            break
        else:
            print("Opção inválida. Escolha uma opção do menu.")


# EXECUÇÃO DOS CAPÍTULOS 1 A 4 E DO PRODUTO

def executar_relatorio_academico():
    print("\\nCAPÍTULO 1 — CONSTRUÇÃO DO MAPA")
    print("Quantidade de estações:", len(estacoes))
    print("Quantidade de portais:", len(mapa.arestas))
    print("\\nRepresentação do grafo pela bibgrafo:")
    print(mapa)

    print("\\nCAPÍTULO 2 — CONHECENDO A REDE")
    print("\\nEstação | Vizinhas alcançáveis | Grau físico")
    for estacao in estacoes:
        print(estacao, "|", ", ".join(vizinhos(mapa, estacao)), "|", grau(mapa, estacao))

    print("\\nEstações alcançáveis a partir de Aurora:")
    print(alcancaveis(mapa, "Aurora"))
    print("\\nEstações a até 2 saltos de Aurora:")
    print(alcancaveis_em(mapa, "Aurora", 2))

    print("\\nCAPÍTULO 3 — BUSCA DE ROTAS")
    origem = escolher_estacao("Estação de origem: ")
    destino = escolher_estacao("Estação de destino: ")

    if origem == destino:
        print("Origem e destino são iguais; não é necessário calcular rota.")
    else:
        print("\\nTipo de busca:")
        print("1 - Rota com menos saltos (busca em largura)")
        print("2 - Rota de menor custo total (Dijkstra)")
        tipo_busca = input("Escolha: ").strip()

        if tipo_busca == "1":
            caminho = rota_menor_saltos(mapa, origem, destino)
            criterio = escolher_criterio()
        elif tipo_busca == "2":
            criterio = escolher_criterio()
            caminho = dijkstra(mapa, origem, destino, criterio)
        else:
            print("Opção inválida. A busca por rotas será ignorada.")
            caminho = []

        print("\\nRESULTADO DA BUSCA")
        mostrar_rota(mapa, caminho, criterio if tipo_busca in ("1", "2") else "tempo")

    mostrar_analise_portais(mapa)
    rede_minima_emergencia(mapa)


def iniciar():
    global portais, direcoes

    if os.path.exists(ARQUIVO_CSV):
        try:
            portais, direcoes = carregar_csv(ARQUIVO_CSV)
            for portal in portais:
                for nome in (portal[1], portal[2]):
                    if nome not in estacoes:
                        estacoes.append(nome)
            print("Mapa carregado de", ARQUIVO_CSV)
        except (KeyError, ValueError, OSError) as erro:
            print("Não foi possível carregar o CSV:", erro)
            print("Apague ou corrija o arquivo para voltar ao mapa original.")

    # ALTERAÇÃO: solicita os pesos personalizados antes dos cálculos de rota.
    configurar_pesos()
    construir_grafo()
    print("=" * 60)
    print("          NAVEGADOR DA CONSTELAÇÃO ÍRIS")
    print("=" * 60)
    executar_relatorio_academico()
    executar_navegador()


if __name__ == "__main__":
    iniciar()
