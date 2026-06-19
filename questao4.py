"""
Questão 4 - Análise de Falha em Microsserviços: BFS e DFS

Grafo da imagem4.png:
  Auth -> [Gateway, Billing]
  Gateway -> [Frontend, MobileApp]
  Billing -> [Notification, Analytics]
  Frontend -> [CacheUI]
  MobileApp -> [CacheUI, Logger]
  Notification -> [Logger]
  Analytics -> []
  CacheUI -> []
  Logger -> []

BFS: propaga a falha por raio (Distância 1, 2, 3...) — ordem de isolamento.
DFS: encontra o caminho linear mais longo antes do primeiro backtrack.
"""

from collections import deque


def mapear_raio_falha_bfs(grafo: dict, no_inicial: str) -> list:
    """
    BFS a partir de no_inicial.
    Retorna lista de nós afetados em ordem de distância crescente.
    O nó inicial não é incluído (ele é a origem da falha, não a vítima).
    """
    if no_inicial not in grafo:
        return []

    visitados = {no_inicial}
    fila = deque([no_inicial])
    ordem_afetados = []

    while fila:
        atual = fila.popleft()
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
                ordem_afetados.append(vizinho)

    return ordem_afetados


def mapear_raio_falha_bfs_por_nivel(grafo: dict, no_inicial: str) -> dict:
    """
    Versão detalhada do BFS que retorna {distancia: [nos]}.
    """
    if no_inicial not in grafo:
        return {}

    visitados = {no_inicial}
    fila = deque([(no_inicial, 0)])
    niveis = {}

    while fila:
        atual, dist = fila.popleft()
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                nivel = dist + 1
                if nivel not in niveis:
                    niveis[nivel] = []
                niveis[nivel].append(vizinho)
                fila.append((vizinho, nivel))

    return niveis


def encontrar_cadeia_profunda_dfs(grafo: dict, no_inicial: str) -> list:
    """
    DFS iterativa que encontra o caminho linear mais longo antes do
    primeiro backtrack.

    "Caminho linear contínuo antes do primeiro backtrack":
    É o caminho direto do nó inicial até o primeiro nó folha
    (sem filhos não visitados), seguindo sempre o primeiro filho disponível.
    """
    if no_inicial not in grafo:
        return []


    visitados = set()
    pilha = [(no_inicial, 0)]
    caminho_atual = [no_inicial]
    visitados.add(no_inicial)

    melhor_caminho = list(caminho_atual)
    primeiro_backtrack = False

    while pilha and not primeiro_backtrack:
        no, idx = pilha[-1]
        filhos = grafo.get(no, [])


        filho_encontrado = False
        while idx < len(filhos):
            filho = filhos[idx]
            idx += 1
            pilha[-1] = (no, idx)

            if filho not in visitados:
                visitados.add(filho)
                pilha.append((filho, 0))
                caminho_atual.append(filho)
                if len(caminho_atual) > len(melhor_caminho):
                    melhor_caminho = list(caminho_atual)
                filho_encontrado = True
                break

        if not filho_encontrado:

            pilha.pop()
            caminho_atual.pop()
            primeiro_backtrack = True

    return melhor_caminho


def encontrar_cadeia_profunda_dfs_recursivo(grafo: dict, no_inicial: str) -> list:
    """
    Versão recursiva do DFS para encontrar o caminho mais longo.
    Faz DFS completa e retorna o maior caminho encontrado.
    """
    melhor = [None]

    def dfs(no, caminho, visitados):
        if len(caminho) > len(melhor[0] or []):
            melhor[0] = list(caminho)

        filhos = grafo.get(no, [])
        for filho in filhos:
            if filho not in visitados:
                visitados.add(filho)
                caminho.append(filho)
                dfs(filho, caminho, visitados)
                caminho.pop()
                visitados.remove(filho)

    visitados = {no_inicial}
    dfs(no_inicial, [no_inicial], visitados)
    return melhor[0] or []


rede_microsservicos = {
    "Auth":         ["Gateway", "Billing"],
    "Gateway":      ["Frontend", "MobileApp"],
    "Billing":      ["Notification", "Analytics"],
    "Frontend":     ["CacheUI"],
    "MobileApp":    ["CacheUI", "Logger"],
    "Notification": ["Logger"],
    "Analytics":    [],
    "CacheUI":      [],
    "Logger":       [],
}


def main():
    print("=" * 60)
    print("QUESTÃO 4 - Análise de Falha em Microsserviços (BFS + DFS)")
    print("=" * 60)

    no_inicial = "Auth"


    print(f"\n{'-'*50}")
    print(f"BFS - Raio de Propagação da Falha a partir de '{no_inicial}'")
    print(f"{'-'*50}")

    niveis = mapear_raio_falha_bfs_por_nivel(rede_microsservicos, no_inicial)
    ordem_bfs = mapear_raio_falha_bfs(rede_microsservicos, no_inicial)

    for dist in sorted(niveis.keys()):
        nos = niveis[dist]
        print(f"  Distância {dist} (isolar primeiro): {nos}")

    print(f"\n  Ordem completa de isolamento (BFS): {ordem_bfs}")


    print(f"\n{'-'*50}")
    print(f"DFS - Caminho Linear Mais Profundo a partir de '{no_inicial}'")
    print(f"{'-'*50}")

    caminho_dfs = encontrar_cadeia_profunda_dfs(rede_microsservicos, no_inicial)
    print(f"  Caminho (antes do 1º backtrack): {caminho_dfs}")
    print(f"  Comprimento: {len(caminho_dfs)} serviços")

    caminho_max = encontrar_cadeia_profunda_dfs_recursivo(rede_microsservicos, no_inicial)
    print(f"\n  Caminho máximo global (DFS completa): {caminho_max}")
    print(f"  Comprimento: {len(caminho_max)} serviços")


    print(f"\n{'-'*50}")
    print("ANÁLISE DO IMPACTO DA FALHA")
    print(f"{'-'*50}")
    print(f"  Nó afetado: {no_inicial}")
    print(f"  Total de serviços impactados: {len(ordem_bfs)}")
    print(f"  Serviços NÃO impactados: Auth (origem)")
    print(f"\n  Interpretação do BFS:")
    print(f"    -> Isole primeiro: {niveis.get(1, [])} (dependem diretamente de Auth)")
    print(f"    -> Depois: {niveis.get(2, [])} (dependem dos intermediários)")
    print(f"    -> Por último: {niveis.get(3, [])} (mais distantes)")


if __name__ == "__main__":
    main()
