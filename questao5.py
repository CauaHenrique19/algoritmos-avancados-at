"""
Questão 5 - Rota do Entregador no Rio de Janeiro

Estruturas implementadas manualmente:
- Min-Heap para Dijkstra e para seleção da heurística gulosa
- Dijkstra com múltiplas origens (Floyd-Warshall seria O(V³), mas como V=8
  e consultas serão ~7*7=49, múltiplos Dijkstra são suficientes: O(V*(E+V)logV))

Heurística gulosa para seleção da próxima entrega:
  score = (-prioridade, custo_deslocamento, risco_atraso, bairro)
  onde risco_atraso = max(0, t + custo - janela_fim)
  Tupla ordenável garante determinismo em empates.
"""

import math


class MinHeap:
    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def _pai(self, i):  return (i - 1) // 2
    def _esq(self, i):  return 2 * i + 1
    def _dir(self, i):  return 2 * i + 2

    def _trocar(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _subir(self, i):
        while i > 0:
            p = self._pai(i)
            if self._data[i] < self._data[p]:
                self._trocar(i, p)
                i = p
            else:
                break

    def _descer(self, i):
        n = len(self._data)
        while True:
            menor = i
            for f in (self._esq(i), self._dir(i)):
                if f < n and self._data[f] < self._data[menor]:
                    menor = f
            if menor != i:
                self._trocar(i, menor)
                i = menor
            else:
                break

    def inserir(self, item):
        self._data.append(item)
        self._subir(len(self._data) - 1)

    def extrair_min(self):
        if not self._data:
            return None
        self._trocar(0, len(self._data) - 1)
        m = self._data.pop()
        if self._data:
            self._descer(0)
        return m

    def vazio(self):
        return len(self._data) == 0


VERTICES = ["Centro", "Barra", "Botafogo", "Copacabana",
            "Ipanema", "Tijuca", "Madureira", "Jacarepagua"]

ARESTAS = [
    ("Centro",      "Botafogo",    18),
    ("Centro",      "Tijuca",      16),
    ("Centro",      "Madureira",   34),
    ("Botafogo",    "Copacabana",  10),
    ("Botafogo",    "Ipanema",     14),
    ("Botafogo",    "Centro",      20),
    ("Copacabana",  "Ipanema",      9),
    ("Copacabana",  "Botafogo",    12),
    ("Copacabana",  "Centro",      28),
    ("Ipanema",     "Copacabana",  10),
    ("Ipanema",     "Botafogo",    16),
    ("Ipanema",     "Barra",       30),
    ("Tijuca",      "Centro",      18),
    ("Tijuca",      "Madureira",   26),
    ("Tijuca",      "Botafogo",    22),
    ("Madureira",   "Tijuca",      30),
    ("Madureira",   "Centro",      35),
    ("Madureira",   "Jacarepagua", 28),
    ("Jacarepagua", "Barra",       18),
    ("Jacarepagua", "Madureira",   26),
    ("Barra",       "Jacarepagua", 16),
    ("Barra",       "Ipanema",     32),
    ("Barra",       "Centro",      40),
]


DELIVERIES = [
    ("Copacabana",  10,  45, 4),
    ("Ipanema",     25,  75, 5),
    ("Tijuca",      15,  60, 3),
    ("Madureira",   60, 130, 3),
    ("Jacarepagua", 80, 150, 2),
    ("Botafogo",    20,  70, 2),
]

HUBS = ["Centro", "Barra"]


def construir_grafo(vertices, arestas):
    grafo = {v: [] for v in vertices}
    for u, v, w in arestas:
        grafo[u].append((v, w))
    return grafo


def dijkstra(grafo: dict, origem: str) -> tuple:
    """
    Dijkstra com Min-Heap manual.
    Retorna (dist, prev) onde:
      dist[v] = custo mínimo de origem até v
      prev[v] = nó anterior no caminho mínimo
    """
    INF = math.inf
    dist = {v: INF for v in grafo}
    prev = {v: None for v in grafo}
    dist[origem] = 0

    heap = MinHeap()
    heap.inserir((0, origem))

    while not heap.vazio():
        d, u = heap.extrair_min()
        if d > dist[u]:
            continue
        for v, w in grafo.get(u, []):
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heap.inserir((nd, v))

    return dist, prev


def reconstruir_caminho(prev: dict, origem: str, destino: str) -> list:
    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = prev.get(atual)
    caminho.reverse()
    if caminho and caminho[0] == origem:
        return caminho
    return []


def travel_cost(dist_matrix: dict, u: str, v: str):
    """Retorna custo mínimo entre u e v, ou inf se não há caminho."""
    if u not in dist_matrix or v not in dist_matrix[u]:
        return math.inf
    return dist_matrix[u][v]


def calcular_todos_caminhos(grafo, pontos_relevantes):
    """
    Múltiplos Dijkstra a partir de cada ponto relevante.
    Justificativa: V=8, consultas ≈ 7×7=49, cada Dijkstra é O((V+E)logV).
    Floyd-Warshall seria O(V³)=512 — similar, mas Dijkstra é mais simples
    de implementar corretamente para grafos esparsos e pesos positivos.
    """
    dist_matrix = {}
    prev_matrix = {}
    for origem in pontos_relevantes:
        dist_matrix[origem], prev_matrix[origem] = dijkstra(grafo, origem)
    return dist_matrix, prev_matrix


def calcular_score(bairro, janela_ini, janela_fim, prioridade, t, dist_matrix, local_atual):
    """
    Score para seleção da próxima entrega (menor = melhor no min-heap).

    Tupla: (-prioridade, custo, risco_atraso, bairro)
      - prioridade negativa: maior prioridade -> menor valor -> sai primeiro
      - custo: menor custo de deslocamento é melhor
      - risco_atraso: penalidade se chegará fora da janela
      - bairro: desempate lexicográfico determinístico
    """
    custo = travel_cost(dist_matrix, local_atual, bairro)
    if custo == math.inf:
        return None

    t_chegada = t + custo
    t_efetivo = max(t_chegada, janela_ini)
    risco = max(0, t_chegada - janela_fim)

    return (-prioridade, custo, risco, bairro)


def rota_gulosa(grafo, dist_matrix, prev_matrix, hub_inicial, entregas):
    """
    Heurística gulosa: seleciona próxima entrega via Min-Heap com score composto.
    """
    t = 0
    local_atual = hub_inicial
    pendentes = list(entregas)
    rota = [hub_inicial]
    log = []
    atrasos = []

    while pendentes:
        heap = MinHeap()
        for (bairro, j_ini, j_fim, prio) in pendentes:
            score = calcular_score(bairro, j_ini, j_fim, prio, t, dist_matrix, local_atual)
            if score is not None:
                heap.inserir((score, bairro, j_ini, j_fim, prio))

        if heap.vazio():
            print("  AVISO: Nenhuma entrega alcançável a partir de", local_atual)
            break

        score_tuple, bairro, j_ini, j_fim, prio = heap.extrair_min()
        custo = travel_cost(dist_matrix, local_atual, bairro)
        t_antes = t
        t_chegada = t + custo
        espera = max(0, j_ini - t_chegada)
        t = t_chegada + espera

        dentro_janela = j_ini <= t_chegada <= j_fim
        status = "NO PRAZO" if dentro_janela else "ATRASADO"

        if not dentro_janela:
            atraso = t_chegada - j_fim if t_chegada > j_fim else 0
            atrasos.append((bairro, t_chegada, atraso))

        log.append({
            "entrega": bairro,
            "t_antes": t_antes,
            "t_depois": t,
            "custo": custo,
            "espera": espera,
            "janela": f"[{j_ini},{j_fim}]",
            "chegada": t_chegada,
            "status": status,
        })


        caminho_trecho = reconstruir_caminho(prev_matrix[local_atual], local_atual, bairro)
        rota.extend(caminho_trecho[1:])

        local_atual = bairro
        pendentes = [(b, ji, jf, p) for (b, ji, jf, p) in pendentes if b != bairro]


    hub_volta = min(HUBS, key=lambda h: travel_cost(dist_matrix, local_atual, h))
    custo_volta = travel_cost(dist_matrix, local_atual, hub_volta)
    t += custo_volta
    caminho_volta = reconstruir_caminho(prev_matrix[local_atual], local_atual, hub_volta)
    rota.extend(caminho_volta[1:])

    return rota, t, log, atrasos, hub_volta


def validar_grafo(grafo):
    print("\nValidação do grafo (consultas de adjacência):")
    for no in ["Centro", "Madureira"]:
        vizinhos = grafo.get(no, [])
        print(f"  Vizinhos de '{no}': {[(v, w) for v, w in vizinhos]}")


def escolher_hub(dist_matrix, entregas):
    """
    Justificativa objetiva: soma dos custos mínimos do hub para todas as entregas.
    O hub com menor soma total é preferido (minimiza deslocamento acumulado).
    """
    bairros = [b for b, _, _, _ in entregas]
    for hub in HUBS:
        total = sum(travel_cost(dist_matrix, hub, b) for b in bairros)
        print(f"  {hub}: soma de custos para entregas = {total} min")
    melhor = min(HUBS, key=lambda h: sum(travel_cost(dist_matrix, h, b) for b in bairros))
    return melhor


def main():
    print("=" * 60)
    print("QUESTÃO 5 - Rota do Entregador (Dijkstra + Heurística Gulosa)")
    print("=" * 60)

    grafo = construir_grafo(VERTICES, ARESTAS)


    validar_grafo(grafo)


    pontos_relevantes = set(HUBS)
    for bairro, _, _, _ in DELIVERIES:
        pontos_relevantes.add(bairro)

    print(f"\nPontos relevantes: {sorted(pontos_relevantes)}")
    print("Executando Dijkstra para cada ponto relevante...")

    dist_matrix, prev_matrix = calcular_todos_caminhos(grafo, pontos_relevantes)


    print("\nEscolha do hub inicial:")
    hub = escolher_hub(dist_matrix, DELIVERIES)
    print(f"  -> Hub selecionado: {hub}")


    print(f"\n{'-'*60}")
    print("LOG DE EXECUÇÃO DA HEURÍSTICA GULOSA")
    print(f"{'-'*60}")

    rota, tempo_total, log, atrasos, hub_volta = rota_gulosa(
        grafo, dist_matrix, prev_matrix, hub, DELIVERIES
    )

    print(f"  {'Entrega':<14} {'t_antes':>7} {'t_depois':>8} {'custo':>6} {'espera':>6} {'janela':>10} {'chegada':>8} {'status'}")
    print(f"  {'-'*80}")
    for l in log:
        print(f"  {l['entrega']:<14} {l['t_antes']:>7} {l['t_depois']:>8} {l['custo']:>6} "
              f"{l['espera']:>6} {l['janela']:>10} {l['chegada']:>8} {l['status']}")


    print(f"\n{'-'*60}")
    print("RELATÓRIO FINAL")
    print(f"{'-'*60}")
    print(f"  Rota completa: {' -> '.join(rota)}")
    print(f"  Hub inicial: {hub}")
    print(f"  Hub de retorno: {hub_volta}")
    print(f"  Tempo total: {tempo_total} min (a partir das 09:00)")

    h = 9 + tempo_total // 60
    m = tempo_total % 60
    print(f"  Chegada ao hub: ~{h:02d}:{m:02d}")

    if atrasos:
        print(f"\n  Entregas fora da janela ({len(atrasos)}):")
        for bairro, chegada, atraso in atrasos:
            print(f"    {bairro}: chegada t={chegada}, atraso={atraso} min")
    else:
        print(f"\n  Todas as entregas dentro da janela!")

    print(f"""
  Justificativa técnica:
  - Por que é NP-difícil?
    O problema é uma variante do TSPTW (Traveling Salesman Problem with
    Time Windows), que é NP-difícil. Com n entregas, existem n! permutações
    possíveis de rotas. As janelas de tempo acrescentam restrições que
    tornam a enumeração intratável para n grande.

  - Por que a heurística é aceitável?
    Usamos uma heurística gulosa com score composto que combina:
    prioridade + custo de deslocamento + risco de atraso.
    A seleção via Min-Heap garante O(n·log n) por decisão.
    A solução encontrada pode não ser ótima, mas respeita a maioria
    das janelas e minimiza o tempo total de forma razoável.

  - Desempate determinístico:
    O score é uma tupla Python (-prioridade, custo, risco, bairro).
    Python compara tuplas lexicograficamente — quando todos os campos
    numéricos empatam, o nome do bairro em ordem alfabética decide,
    garantindo determinismo total independente da ordem de inserção.
""")


if __name__ == "__main__":
    main()
