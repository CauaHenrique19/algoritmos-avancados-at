"""
Questão 1 - Agendador Otimizado com Min-Heap e Lazy Evaluation

Estratégia:
- Min-Heap manual (sem heapq)
- Lazy Evaluation: insere com prioridade mínima (tempo de execução puro)
  e ao extrair, verifica se a tecnologia atual ainda valida essa prioridade.
  Se não for válida (tecnologia mudou), reinsere com prioridade corrigida.
"""

import time
import random


class MinHeap:
    """Min-Heap implementado manualmente."""

    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def _pai(self, i):
        return (i - 1) // 2

    def _filho_esq(self, i):
        return 2 * i + 1

    def _filho_dir(self, i):
        return 2 * i + 2

    def _trocar(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _subir(self, i):
        while i > 0:
            p = self._pai(i)
            if self._data[i][0] < self._data[p][0]:
                self._trocar(i, p)
                i = p
            else:
                break

    def _descer(self, i):
        n = len(self._data)
        while True:
            menor = i
            esq = self._filho_esq(i)
            dir_ = self._filho_dir(i)
            if esq < n and self._data[esq][0] < self._data[menor][0]:
                menor = esq
            if dir_ < n and self._data[dir_][0] < self._data[menor][0]:
                menor = dir_
            if menor != i:
                self._trocar(i, menor)
                i = menor
            else:
                break

    def inserir(self, prioridade, item):
        self._data.append((prioridade, item))
        self._subir(len(self._data) - 1)

    def extrair_min(self):
        if not self._data:
            return None
        self._trocar(0, len(self._data) - 1)
        minimo = self._data.pop()
        if self._data:
            self._descer(0)
        return minimo

    def vazio(self):
        return len(self._data) == 0


class AgendadorOtimizado:
    """
    Agendador de tarefas com Heap manual e Lazy Evaluation.

    Ao adicionar uma tarefa, insere com prioridade = tempo_execucao (mínima possível).
    Ao executar, verifica se a tecnologia atual bate com a tarefa:
      - Se bate: prioridade já está correta (tempo_execucao)
      - Se não bate: prioridade correta = tempo_execucao + penalidade
    Se a prioridade extraída não reflete o contexto atual, reinsere com valor corrigido.
    """

    def __init__(self):
        self._heap = MinHeap()
        self._tecnologia_atual = None

    def adicionar_tarefa(self, id_tarefa: str, tempo: int, tecnologia: str):

        self._heap.inserir(tempo, (id_tarefa, tempo, tecnologia))

    def executar_proxima(self, tecnologia_atual: str, penalidade: int) -> str:
        self._tecnologia_atual = tecnologia_atual

        while not self._heap.vazio():
            prioridade_extraida, (id_tarefa, tempo, tecnologia) = self._heap.extrair_min()


            if tecnologia == tecnologia_atual:
                prioridade_correta = tempo
            else:
                prioridade_correta = tempo + penalidade


            if prioridade_extraida < prioridade_correta:
                self._heap.inserir(prioridade_correta, (id_tarefa, tempo, tecnologia))
                continue


            self._tecnologia_atual = tecnologia
            return id_tarefa

        return None


def teste_basico():
    print("=" * 60)
    print("QUESTÃO 1 - Agendador Otimizado (Min-Heap + Lazy Evaluation)")
    print("=" * 60)

    tarefas_iniciais = [
        ("T1", 15, "Python"),
        ("T2",  8, "Java"),
        ("T3", 22, "Docker"),
        ("T4",  5, "Java"),
        ("T5", 12, "Python"),
        ("T6", 18, "Docker"),
        ("T7",  4, "C++"),
    ]

    agendador = AgendadorOtimizado()
    for id_t, tempo, tec in tarefas_iniciais:
        agendador.adicionar_tarefa(id_t, tempo, tec)

    print("\nOrdem de execução (penalidade=10, início sem tecnologia definida):")
    tecnologia_atual = None
    penalidade = 10
    ordem = []

    while True:
        proxima = agendador.executar_proxima(tecnologia_atual, penalidade)
        if proxima is None:
            break

        tec_map = {t[0]: t[2] for t in tarefas_iniciais}
        tecnologia_atual = tec_map[proxima]
        ordem.append(proxima)
        print(f"  Executando: {proxima} [{tecnologia_atual}]")

    print(f"\nSequência final: {ordem}")


def teste_performance():
    print("\n" + "=" * 60)
    print("TESTE DE PERFORMANCE - 50.000 tarefas")
    print("=" * 60)

    tecnologias = ["Python", "Java", "Docker", "C++", "Go", "Rust"]
    agendador = AgendadorOtimizado()

    random.seed(42)
    n = 50_000
    tarefas = [(f"T{i}", random.randint(1, 1000), random.choice(tecnologias))
               for i in range(n)]

    t0 = time.time()
    for id_t, tempo, tec in tarefas:
        agendador.adicionar_tarefa(id_t, tempo, tec)

    tec_atual = ""
    penalidade = 50
    count = 0
    while True:
        proxima = agendador.executar_proxima(tec_atual, penalidade)
        if proxima is None:
            break
        count += 1
        tec_atual = agendador._tecnologia_atual

    elapsed = time.time() - t0
    print(f"  Tarefas processadas: {count}")
    print(f"  Tempo total: {elapsed:.4f}s")
    print(f"  Status: {'OK (< 0.5s)' if elapsed < 0.5 else 'LENTO (> 0.5s)'}")


if __name__ == "__main__":
    teste_basico()
    teste_performance()
