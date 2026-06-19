"""
Questão 2 - BuscadorPrefixo: Trie + Min-Heap para Top-K sugestões

Estruturas implementadas manualmente:
- TrieNode / Trie: árvore de prefixos
- MinHeap de tamanho fixo K para manter os top-K durante a busca

Estratégia para top-K com ordem correta (maior peso primeiro, empate lexicográfico):
- Chave no heap: (peso, InvStr(termo))
  - min-heap remove o de MENOR peso (o pior candidato)
  - Para mesmo peso, InvStr inverte a comparação de strings:
    InvStr('computador') < InvStr('computacao') (porque 'd'>'c'),
    logo o alfabeticamente POSTERIOR é removido primeiro → mantemos o anterior ✓
- Ao extrair tudo em ordem crescente e inverter: peso descendente, empate ascending ✓
"""


class InvStr:
    """Wrapper para inverter a comparação lexicográfica em tuplas do heap."""
    __slots__ = ('s',)

    def __init__(self, s):
        self.s = s

    def __lt__(self, o):  return self.s > o.s
    def __le__(self, o):  return self.s >= o.s
    def __gt__(self, o):  return self.s < o.s
    def __ge__(self, o):  return self.s <= o.s
    def __eq__(self, o):  return self.s == o.s
    def __repr__(self):   return f'InvStr({self.s!r})'


class MinHeap:
    """
    Min-Heap genérico. Quando capacidade é definida, mantém no máximo K elementos:
    ao exceder, remove o menor (o pior candidato para top-K).
    """

    def __init__(self, capacidade=None):
        self._data = []
        self._capacidade = capacidade

    def __len__(self):
        return len(self._data)

    def _pai(self, i):  return (i - 1) // 2
    def _esq(self, i):  return 2 * i + 1
    def _dir(self, i):  return 2 * i + 2

    def _trocar(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _subir(self, i):
        data = self._data
        while i > 0:
            p = self._pai(i)
            if data[i] < data[p]:
                self._trocar(i, p)
                i = p
            else:
                break

    def _descer(self, i):
        data = self._data
        n = len(data)
        while True:
            menor = i
            esq, dir_ = self._esq(i), self._dir(i)
            if esq < n and data[esq] < data[menor]:
                menor = esq
            if dir_ < n and data[dir_] < data[menor]:
                menor = dir_
            if menor != i:
                self._trocar(i, menor)
                i = menor
            else:
                break

    def inserir(self, item):
        self._data.append(item)
        self._subir(len(self._data) - 1)
        if self._capacidade and len(self._data) > self._capacidade:
            self.extrair_min()

    def extrair_min(self):
        if not self._data:
            return None
        self._trocar(0, len(self._data) - 1)
        m = self._data.pop()
        if self._data:
            self._descer(0)
        return m

    def extrair_todos_ordenados(self):
        resultado = []
        while self._data:
            resultado.append(self.extrair_min())
        return resultado

    def vazio(self):
        return len(self._data) == 0


class TrieNode:
    __slots__ = ('filhos', 'fim_palavra', 'peso')

    def __init__(self):
        self.filhos = {}
        self.fim_palavra = False
        self.peso = 0


class BuscadorPrefixo:
    """
    Trie com suporte a Top-K via Min-Heap de tamanho fixo.

    inserir_termo: O(L)
    sugerir_top_k: O(L + N·log K), onde N = nós na subárvore do prefixo
    """

    def __init__(self):
        self._raiz = TrieNode()

    def inserir_termo(self, termo: str, peso: int):
        no = self._raiz
        for char in termo:
            if char not in no.filhos:
                no.filhos[char] = TrieNode()
            no = no.filhos[char]
        if no.fim_palavra:
            if peso > no.peso:
                no.peso = peso
        else:
            no.fim_palavra = True
            no.peso = peso

    def sugerir_top_k(self, prefixo: str, k: int) -> list:

        no = self._raiz
        for char in prefixo:
            if char not in no.filhos:
                return []
            no = no.filhos[char]


        heap = MinHeap(capacidade=k)
        self._dfs_coleta(no, prefixo, heap)


        itens = heap.extrair_todos_ordenados()
        return [item[1].s for item in reversed(itens)]

    def _dfs_coleta(self, no: TrieNode, palavra_atual: str, heap: MinHeap):
        if no.fim_palavra:
            heap.inserir((no.peso, InvStr(palavra_atual)))

        for char in sorted(no.filhos.keys()):
            self._dfs_coleta(no.filhos[char], palavra_atual + char, heap)


def main():
    print("=" * 60)
    print("QUESTÃO 2 - BuscadorPrefixo (Trie + Min-Heap Top-K)")
    print("=" * 60)

    banco_de_palavras = [
        ("teclado",      45),
        ("tecnologia",   90),
        ("tecnico",      75),
        ("tecido",       30),
        ("computacao",  100),
        ("computador",  100),
        ("compilador",   85),
        ("complexo",     85),
        ("componente",   60),
        ("compartilhar", 95),
        ("comunidade",   70),
        ("comunismo",    10),
        ("copo",         40),
        ("carro",        55),
    ]

    buscador = BuscadorPrefixo()
    for termo, peso in banco_de_palavras:
        buscador.inserir_termo(termo, peso)

    testes = [
        ("tec", 3),
        ("com", 5),
        ("comp", 4),
        ("ca", 2),
        ("xyz", 3),
        ("co", 10),
    ]

    peso_map = {t: p for t, p in banco_de_palavras}

    for prefixo, k in testes:
        resultado = buscador.sugerir_top_k(prefixo, k)
        print(f"\n  sugerir_top_k('{prefixo}', k={k}):")
        if resultado:
            for i, termo in enumerate(resultado, 1):
                print(f"    {i}. {termo} (peso={peso_map.get(termo, '?')})")
        else:
            print(f"    (nenhuma sugestão)")

    print("\n  Testando atualização de peso (teclado: 45 -> 99):")
    buscador.inserir_termo("teclado", 99)
    r = buscador.sugerir_top_k("tec", 3)
    print(f"  Top-3 'tec': {r}  (esperado: ['teclado', 'tecnologia', 'tecnico'])")

    print("\n  Testando empate lexicográfico (computacao vs computador, peso=100):")
    r = buscador.sugerir_top_k("compu", 2)
    print(f"  Top-2 'compu': {r}  (esperado: ['computacao', 'computador'])")

    print("\n  Testando empate compilador vs complexo (peso=85):")
    r = buscador.sugerir_top_k("comp", 2)
    print(f"  Top-2 'comp' (excluindo >85): esperado que inclua compartilhar(95)")
    r2 = buscador.sugerir_top_k("compl", 2)
    print(f"  Top-2 'compl': {r2}  (esperado: ['compilador', 'complexo'] — alpha asc)")


if __name__ == "__main__":
    main()
