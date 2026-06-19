"""
Questao 6 - Complexidade e Intratabilidade: NP-completude e Pseudo-polinomialidade

Esta questao e teorica. O arquivo apresenta a resposta formatada como
codigo Python executavel (print) para facilitar a exibicao.
"""


def main():
    print("=" * 70)
    print("QUESTAO 6 - Intratabilidade e Complexidade Computacional")
    print("=" * 70)

    print("""
======================================================================
ITEM (a) - A reducao Pi_new <=_p PP prova que Pi_new e NP-completo?
======================================================================

RESPOSTA: NAO. A reducao criada pelo estudante e insuficiente e na
direcao errada.

ANALISE FORMAL:

Para provar que Pi_new e NP-completo, dois requisitos devem ser
satisfeitos SIMULTANEAMENTE:

  1) Pi_new pertence a NP  (ja demonstrado pelo estudante)
  2) Pi_new e NP-dificil, i.e., todo problema em NP se reduz
     polinomialmente a Pi_new

Para o passo (2), a estrategia correta de reducao e:
  PP <=_p Pi_new   (PP se reduz POLINOMIALMENTE a Pi_new)

  Leitura: "qualquer instancia de PP pode ser transformada, em tempo
  polinomial, em uma instancia de Pi_new."

O que o estudante fez foi o oposto:
  Pi_new <=_p PP   (Pi_new se reduz a PP)

INTERPRETACAO DO ERRO:

  Pi_new <=_p PP significa que Pi_new "nao e mais dificil" que PP.
  Isso apenas diz que se soubermos resolver PP eficientemente,
  tambem resolveremos Pi_new eficientemente.

  Isso NAO prova que Pi_new e NP-dificil.

ANALOGIA: Se A <=_p B (A reduz a B), e B que e "pelo menos tao
dificil quanto A", nao o contrario.

DIRECAO CORRETA:

  Para provar NP-completude de Pi_new:
    Passo 1: Provar Pi_new in NP  [OK - ja feito]
    Passo 2: Escolher problema NP-completo conhecido (ex: PP)
    Passo 3: Mostrar PP <=_p Pi_new, i.e., construir reducao
             f: instancia de PP -> instancia de Pi_new tal que:
             * f e computavel em tempo polinomial
             * PP tem solucao "sim" <=> Pi_new(f(entrada)) tem "sim"

  Essa direcao garante que se Pi_new fosse facil (P), entao PP
  tambem seria facil, contradizendo a NP-completude de PP.
  Portanto Pi_new tambem nao pode ser facil => Pi_new e NP-dificil.
""")

    print("""
======================================================================
ITEM (b) - O algoritmo O(n*W) prova que P = NP?
======================================================================

RESPOSTA: NAO. A conclusao do estudante esta INCORRETA.

O ERRO CONCEITUAL: Complexidade Pseudo-Polinomial

  O algoritmo tem complexidade O(n * W), onde W e o VALOR NUMERICO
  maximo da entrada, nao o seu TAMANHO DE REPRESENTACAO.

  Em teoria da complexidade, o "tamanho da entrada" de um numero W
  e medido em bits: b = floor(log2(W)) + 1.
  Logo: W = O(2^b)

  Substituindo: O(n * W) = O(n * 2^b)

  Esta e uma complexidade EXPONENCIAL em relacao ao tamanho real
  da entrada (em bits), nao polinomial!

DEFINICAO: Complexidade Pseudo-Polinomial

  Um algoritmo e pseudo-polinomial se seu tempo de execucao e
  polinomial nos VALORES numericos da entrada, mas exponencial
  no TAMANHO (em bits) da entrada.

  Exemplos classicos:
  * Problema da Mochila 0/1:    O(n * W) -> pseudo-polinomial
  * Problema da Particao (PP):  O(n * S) -> pseudo-polinomial
  * Subset-Sum:                 O(n * T) -> pseudo-polinomial

O PROBLEMA DA PARTICAO E NP-COMPLETUDE FRACA:

  O Problema da Particao (PP) e NP-completo FRACAMENTE.
  Isso significa que:
  * PP e NP-completo quando os numeros podem ser grandes (W grande)
  * PP admite algoritmo pseudo-polinomial (via Programacao Dinamica)
  * PP seria resolvel em tempo polinomial se W fosse limitado
    por um polinomio em n

  Um problema e NP-completo FORTEMENTE se permanece NP-completo
  mesmo quando todos os valores numericos sao limitados por um
  polinomio no tamanho da entrada. Nesses casos, NAO existe
  algoritmo pseudo-polinomial (assumindo P != NP).

  Exemplos de NP-completos FORTES: 3-SAT, Clique, Graph Coloring.

POR QUE NAO PROVA P = NP:

  O algoritmo O(n * W) resolve Pi_new em tempo pseudo-polinomial.
  Isso e perfeitamente compativel com Pi_new ser NP-completo FRACO:
  nao implica que Pi_new pertence a P.

  Para provar P = NP via este resultado, seria necessario um
  algoritmo genuinamente polinomial: O(n^k) para algum k fixo,
  sem dependencia do VALOR W, apenas do TAMANHO da entrada.

CONCLUSAO:

  O estudante confundiu "polinomial nos valores" com "polinomial
  no tamanho". O algoritmo O(n*W) e eficiente na pratica para
  valores W moderados, mas nao constitui prova de que P = NP.
  A existencia de algoritmos pseudo-polinomiais para PP e conhecida
  ha decadas e nao altera o status de NP-completude do problema.
""")


if __name__ == "__main__":
    main()
