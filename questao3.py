"""
Questão 3 - Rede de Fibra Óptica: MST com Grau Limitado + Aresta Crítica e Backup

Grafo extraído da imagem3.png (cidades da Espanha).

Algoritmo:
1. MST com restrição de grau (variante de Kruskal com verificação de grau):
   - Ordena arestas por peso (implementação manual de sort)
   - Union-Find manual para detectar ciclos
   - Grau máximo = 3 para todas as cidades, exceto Madrid = 4

2. Aresta crítica: para cada aresta da MST, remove-a e testa se a árvore
   ainda conecta tudo. Se não conecta, calcula o custo da melhor aresta
   de substituição (menor aresta fora da MST que reconecta as componentes).
   A aresta crítica é a que causa o maior aumento de custo.
"""


class UnionFind:
    def __init__(self, nos):
        self.pai = {n: n for n in nos}
        self.rank = {n: 0 for n in nos}

    def encontrar(self, x):
        if self.pai[x] != x:
            self.pai[x] = self.encontrar(self.pai[x])
        return self.pai[x]

    def unir(self, x, y):
        rx, ry = self.encontrar(x), self.encontrar(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.pai[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        return True

    def conectados(self, x, y):
        return self.encontrar(x) == self.encontrar(y)


def merge_sort(lst, key=lambda x: x):
    if len(lst) <= 1:
        return lst
    mid = len(lst) // 2
    esq = merge_sort(lst[:mid], key)
    dir_ = merge_sort(lst[mid:], key)
    return _merge(esq, dir_, key)

def _merge(esq, dir_, key):
    resultado = []
    i = j = 0
    while i < len(esq) and j < len(dir_):
        if key(esq[i]) <= key(dir_[j]):
            resultado.append(esq[i]); i += 1
        else:
            resultado.append(dir_[j]); j += 1
    resultado.extend(esq[i:])
    resultado.extend(dir_[j:])
    return resultado


CIDADES = [
    "Coruña", "Oviedo", "Vigo", "Bilbao", "Zaragoza", "Gerona",
    "Barcelona", "Valladolid", "Madrid", "Badajoz", "Jaén",
    "Sevilla", "Cádiz", "Granada", "Murcia", "Valencia",
    "Albacete", "Júcar",
]


ARESTAS = [
    ("Coruña",    "Vigo",       171),
    ("Coruña",    "Oviedo",     171),
    ("Oviedo",    "Bilbao",     304),
    ("Oviedo",    "Valladolid", 455),
    ("Vigo",      "Valladolid", 356),
    ("Bilbao",    "Zaragoza",   324),
    ("Bilbao",    "Valladolid", 280),
    ("Bilbao",    "Madrid",     395),
    ("Zaragoza",  "Barcelona",  296),
    ("Zaragoza",  "Madrid",     325),
    ("Gerona",    "Barcelona",  100),
    ("Barcelona", "Valencia",   349),
    ("Valladolid","Madrid",     193),
    ("Madrid",    "Badajoz",    403),
    ("Madrid",    "Albacete",   251),
    ("Madrid",    "Valencia",   191),
    ("Madrid",    "Jaén",       335),
    ("Albacete",  "Valencia",   241),
    ("Albacete",  "Murcia",     150),
    ("Albacete",  "Jaén",        98),
    ("Jaén",      "Sevilla",    242),
    ("Jaén",      "Granada",    256),
    ("Sevilla",   "Cádiz",      125),
    ("Granada",   "Murcia",     278),
    ("Valencia",  "Murcia",     241),
]

GRAU_MAXIMO = {"Madrid": 4}
GRAU_PADRAO = 3


def mst_grau_limitado(cidades, arestas):
    """Kruskal modificado com restrição de grau."""
    grau = {c: 0 for c in cidades}
    uf = UnionFind(cidades)
    arestas_ord = merge_sort(arestas, key=lambda e: e[2])

    mst = []
    custo_total = 0

    for (u, v, w) in arestas_ord:
        if u not in grau or v not in grau:
            continue
        max_u = GRAU_MAXIMO.get(u, GRAU_PADRAO)
        max_v = GRAU_MAXIMO.get(v, GRAU_PADRAO)

        if grau[u] >= max_u or grau[v] >= max_v:
            continue
        if uf.conectados(u, v):
            continue

        uf.unir(u, v)
        grau[u] += 1
        grau[v] += 1
        mst.append((u, v, w))
        custo_total += w

    return mst, custo_total, grau


def encontrar_aresta_backup(mst, todas_arestas, cidades):
    """
    Para cada aresta da MST:
      - Remove-a, verifica se ainda conecta (se sim, não é ponte → ignora)
      - Se não conecta: encontra a menor aresta fora da MST que reconecta
      - Calcula aumento de custo
    Retorna (aresta_critica, aresta_backup, aumento_custo)
    """
    mst_set = set()
    for (u, v, w) in mst:
        mst_set.add((min(u,v), max(u,v)))

    arestas_fora = [(u, v, w) for (u, v, w) in todas_arestas
                    if (min(u,v), max(u,v)) not in mst_set]
    arestas_fora_ord = merge_sort(arestas_fora, key=lambda e: e[2])

    melhor_critica = None
    melhor_backup = None
    maior_aumento = -1

    for aresta_removida in mst:
        (ur, vr, wr) = aresta_removida
        mst_sem = [(u, v, w) for (u, v, w) in mst if (u, v, w) != aresta_removida]


        uf2 = UnionFind(cidades)
        for (u, v, w) in mst_sem:
            uf2.unir(u, v)

        comp_ur = uf2.encontrar(ur)
        comp_vr = uf2.encontrar(vr)


        backup = None
        for (u2, v2, w2) in arestas_fora_ord:
            if u2 not in cidades or v2 not in cidades:
                continue
            c1, c2 = uf2.encontrar(u2), uf2.encontrar(v2)

            if {c1, c2} == {comp_ur, comp_vr}:
                backup = (u2, v2, w2)
                break

        if backup is None:

            aumento = float('inf')
        else:
            aumento = backup[2] - wr

        if aumento > maior_aumento:
            maior_aumento = aumento
            melhor_critica = aresta_removida
            melhor_backup = backup

    return melhor_critica, melhor_backup, maior_aumento


def main():
    print("=" * 60)
    print("QUESTÃO 3 - Rede de Fibra Óptica (MST + Grau + Resiliência)")
    print("=" * 60)


    cidades_set = set()
    for u, v, _ in ARESTAS:
        cidades_set.add(u)
        cidades_set.add(v)
    cidades = list(cidades_set)

    print(f"\nCidades no mapa: {len(cidades)}")
    print(f"Arestas disponíveis: {len(ARESTAS)}")

    mst, custo, graus = mst_grau_limitado(cidades, ARESTAS)

    print(f"\n{'-'*50}")
    print(f"MST COM RESTRIÇÃO DE GRAU")
    print(f"{'-'*50}")
    print(f"{'Segmento':<30} {'Custo':>6}")
    print(f"{'-'*50}")
    for (u, v, w) in mst:
        print(f"  {u} <-> {v:<20} {w:>6} km")
    print(f"{'-'*50}")
    print(f"  Custo total: {custo} km")
    print(f"  Arestas na MST: {len(mst)}")

    print(f"\nGrau das cidades na MST:")
    for cidade in sorted(graus.keys()):
        if graus[cidade] > 0:
            maximo = GRAU_MAXIMO.get(cidade, GRAU_PADRAO)
            print(f"  {cidade}: {graus[cidade]}/{maximo}")

    print(f"\n{'-'*50}")
    print(f"ANÁLISE DE RESILIÊNCIA - ARESTA CRÍTICA")
    print(f"{'-'*50}")

    critica, backup, aumento = encontrar_aresta_backup(mst, ARESTAS, cidades)

    if critica:
        print(f"  Aresta mais crítica: {critica[0]} <-> {critica[1]} (custo={critica[2]})")
        if backup:
            print(f"  Aresta de backup:    {backup[0]} <-> {backup[1]} (custo={backup[2]})")
            custo_ajustado = custo - critica[2] + backup[2]
            print(f"  Aumento de custo:    +{aumento} km")
            print(f"  Custo ajustado total: {custo_ajustado} km")
        else:
            print(f"  ATENÇÃO: Sem backup disponível — rede não pode ser reconectada!")
    else:
        print("  Nenhuma aresta crítica identificada.")


if __name__ == "__main__":
    main()
