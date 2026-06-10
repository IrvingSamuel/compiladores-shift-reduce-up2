---
title: "Simulador de Pilha Shift-Reduce"
subtitle: "Avaliação Prática PBL — Componentes de Compiladores (UP2)"
date: "Junho de 2026"
lang: pt-BR
geometry: margin=2.5cm
fontsize: 11pt
---

# Introdução

Este relatório descreve a implementação de um **Simulador de Pilha Shift-Reduce**, desenvolvido como projeto prático da disciplina de Compiladores (UP2). O objetivo central é aplicar de forma concreta os conceitos de análise sintática ascendente (bottom-up), demonstrando o comportamento passo a passo de um parser LR ao processar expressões aritméticas.

## Contexto Teórico

O método Shift-Reduce é a base dos parsers LR, amplamente utilizados em compiladores reais. A ideia fundamental é manter uma **pilha** que acumula os símbolos já lidos, e tomar a cada passo uma de duas ações:

- **Shift** — Empilhar o próximo token da entrada e avançar o ponteiro de leitura.
- **Reduce** — Substituir o topo da pilha por um não-terminal, de acordo com uma regra de produção da gramática.

A decisão entre Shift e Reduce é tomada consultando as tabelas **ACTION** (para terminais) e **GOTO** (para não-terminais), calculadas previamente a partir dos itens LR da gramática.

## Gramática Utilizada

A gramática implementada reconhece expressões aritméticas com adição, multiplicação e parênteses, respeitando a precedência de operadores:

```
0: E' -> E             (produção aumentada)
1: E  -> E + T
2: E  -> T
3: T  -> T * F
4: T  -> F
5: F  -> ( E )
6: F  -> id
7: F  -> num
```

Os terminais aceitos são: `id`, `num`, `+`, `*`, `(`, `)`, `$`.

## Autores

- George Luis
- Irving Samuel
- João Gabryel

## Linguagem e Organização

O projeto foi implementado em **Python 3.10+**, utilizando exclusivamente a biblioteca padrão. Cada componente foi isolado em um módulo separado para facilitar leitura e manutenção:

- `grammar.py` — produções e operações auxiliares sobre a gramática;
- `parse_table.py` — tabelas ACTION e GOTO embutidas no código;
- `lexer.py` — tokenização e validação da entrada;
- `shift_reduce.py` — motor do parser com pilha, loop principal e formatação do trace;
- `main.py` — interface de linha de comando.

---

# Metodologia de Implementação

## Estruturas de Dados

### Pilha (Pilha de Estados)

A pilha LR é implementada como um `list` Python:

```python
self.state_stack: list[int] = [0]   # pilha de estados
self.symbol_stack: list[str] = []   # pilha de símbolos (para exibição)
```

Duas listas paralelas são mantidas: `state_stack` guarda os estados usados pelo algoritmo LR; `symbol_stack` guarda os símbolos gramaticais correspondentes para exibição tabular. Acessar o topo da pilha de estados é simplesmente `self.state_stack[-1]`.

### Tabela ACTION

Implementada como um dicionário Python com chaves `(estado, terminal)`:

```python
ACTION: dict[tuple[int, str], str] = {
    (0, "id"):  "s5",   # Shift para estado 5
    (0, "num"): "s6",
    (1, "$"):   "acc",  # Aceitar
    (2, "+"):   "r2",   # Reduce pela produção 2
    # ...
}
```

O valor `"sN"` indica Shift para o estado N; `"rN"` indica Reduce pela produção N; `"acc"` indica aceite. A ausência de uma chave representa um erro de sintaxe.

### Tabela GOTO

Também um dicionário, com chaves `(estado, não-terminal)`:

```python
GOTO: dict[tuple[int, str], int] = {
    (0, "E"):  1,
    (0, "T"):  2,
    (0, "F"):  3,
    # ...
}
```

### Produções

As produções são armazenadas como uma lista de tuplas `(LHS, [RHS...])`:

```python
PRODUCTIONS: list[tuple[str, list[str]]] = [
    ("E'", ["E"]),
    ("E",  ["E", "+", "T"]),
    ("E",  ["T"]),
    # ...
]
```

## Algoritmo Principal

O loop do parser, implementado em `ShiftReduceParser.parse()`, segue o pseudocódigo clássico:

```
enquanto verdadeiro:
    estado = topo da pilha de estados
    lookahead = próximo token da entrada

    se (estado, lookahead) não está em ACTION:
        lançar ParseError

    ação = ACTION[(estado, lookahead)]

    se ação == "acc":
        registrar passo ACEITAR; parar

    se ação começa com "s" (Shift):
        próximo_estado = número após "s"
        registrar passo SHIFT
        empilhar lookahead em symbol_stack
        empilhar próximo_estado em state_stack
        avançar ponteiro de entrada

    se ação começa com "r" (Reduce):
        prod_id = número após "r"
        tamanho = comprimento do lado direito da produção prod_id
        registrar passo REDUCE com a produção
        desempilhar tamanho símbolos e estados
        não_terminal = lado esquerdo da produção
        goto_estado = GOTO[(estado_atual, não_terminal)]
        empilhar não_terminal e goto_estado
```

## Construção da Tabela SLR

A tabela foi construída manualmente a partir dos **itens LR(0)** da gramática. O processo envolve:

1. Calcular o fechamento (closure) de cada conjunto de itens.
2. Calcular as transições (goto de itens) para obter os 13 estados do autômato.
3. Preencher ACTION com Shift onde há transições sobre terminais, Reduce (usando conjuntos FOLLOW) onde o item tem o ponto no final, e `acc` quando E' -> E . com lookahead `$`.
4. Preencher GOTO com as transições sobre não-terminais.

O autômato resultante possui 13 estados (0–12) e nenhum conflito Shift/Reduce, o que confirma que a gramática é SLR(1).

## Fluxo de Execução

```
Entrada (string) → lexer.tokenize() → [tokens]
                                          │
                               ShiftReduceParser(tokens)
                                          │
                          ┌───────────────┴──────────────────┐
                          │  Loop: consulta ACTION / GOTO     │
                          │  Registra Steps em self.steps     │
                          └───────────────┬──────────────────┘
                                          │
                             parser.print_trace() → terminal
```

---

# Casos de Teste

Todos os casos abaixo foram executados com `python main.py "<expressão>"`. O resultado completo de cada caso é apresentado a seguir.

## Caso 1 — Expressão simples: `id + num`

**Comando:**
```bash
python main.py "id + num"
```

**Saída:**
```
════════════════════════════════════════════════════════════
  Entrada: id + num
════════════════════════════════════════════════════════════
  Tokens : id + num $

 Passo │ Pilha           │ Entrada    │ Ação
───────┼─────────────────┼────────────┼─────────────────────────────
 1     │ 0               │ id + num $ │ SHIFT  'id'  -> estado 5
 2     │ 0 id 5          │ + num $    │ REDUCE F -> id  (prod 6)
 3     │ 0 F 3           │ + num $    │ REDUCE T -> F  (prod 4)
 4     │ 0 T 2           │ + num $    │ REDUCE E -> T  (prod 2)
 5     │ 0 E 1           │ + num $    │ SHIFT  '+'  -> estado 7
 6     │ 0 E 1 + 7       │ num $      │ SHIFT  'num'  -> estado 6
 7     │ 0 E 1 + 7 num 6 │ $          │ REDUCE F -> num  (prod 7)
 8     │ 0 E 1 + 7 F 3   │ $          │ REDUCE T -> F  (prod 4)
 9     │ 0 E 1 + 7 T 10  │ $          │ REDUCE E -> E + T  (prod 1)
 10    │ 0 E 1           │ $          │ ACEITAR

  Resultado: ACEITO
```

**Análise:** O simulador reduz `id` a `F`, depois a `T`, depois a `E` antes de consumir o `+`, demonstrando a estratégia bottom-up.

---

## Caso 2 — Precedência de `*` sobre `+`: `id + num * id`

**Comando:**
```bash
python main.py "id + num * id"
```

**Saída:**
```
════════════════════════════════════════════════════════════
  Entrada: id + num * id
════════════════════════════════════════════════════════════
  Tokens : id + num * id $

 Passo │ Pilha                   │ Entrada         │ Ação
───────┼─────────────────────────┼─────────────────┼─────────────────────────────
 1     │ 0                       │ id + num * id $ │ SHIFT  'id'  -> estado 5
 2     │ 0 id 5                  │ + num * id $    │ REDUCE F -> id  (prod 6)
 3     │ 0 F 3                   │ + num * id $    │ REDUCE T -> F  (prod 4)
 4     │ 0 T 2                   │ + num * id $    │ REDUCE E -> T  (prod 2)
 5     │ 0 E 1                   │ + num * id $    │ SHIFT  '+'  -> estado 7
 6     │ 0 E 1 + 7               │ num * id $      │ SHIFT  'num'  -> estado 6
 7     │ 0 E 1 + 7 num 6         │ * id $          │ REDUCE F -> num  (prod 7)
 8     │ 0 E 1 + 7 F 3           │ * id $          │ REDUCE T -> F  (prod 4)
 9     │ 0 E 1 + 7 T 10          │ * id $          │ SHIFT  '*'  -> estado 8
 10    │ 0 E 1 + 7 T 10 * 8      │ id $            │ SHIFT  'id'  -> estado 5
 11    │ 0 E 1 + 7 T 10 * 8 id 5 │ $               │ REDUCE F -> id  (prod 6)
 12    │ 0 E 1 + 7 T 10 * 8 F 11 │ $               │ REDUCE T -> T * F  (prod 3)
 13    │ 0 E 1 + 7 T 10          │ $               │ REDUCE E -> E + T  (prod 1)
 14    │ 0 E 1                   │ $               │ ACEITAR

  Resultado: ACEITO
```

**Análise:** A redução `T -> T * F` (passo 12) ocorre antes de `E -> E + T` (passo 13), comprovando que a gramática codifica corretamente a precedência de `*` sobre `+`.

---

## Caso 3 — Parênteses forçam ordem: `( id + num ) * id`

**Comando:**
```bash
python main.py "( id + num ) * id"
```

**Saída:**
```
════════════════════════════════════════════════════════════
  Entrada: ( id + num ) * id
════════════════════════════════════════════════════════════
  Tokens : ( id + num ) * id $

 Passo │ Pilha               │ Entrada             │ Ação
───────┼─────────────────────┼─────────────────────┼─────────────────────────────
 1     │ 0                   │ ( id + num ) * id $ │ SHIFT  '('  -> estado 4
 2     │ 0 ( 4               │ id + num ) * id $   │ SHIFT  'id'  -> estado 5
 3     │ 0 ( 4 id 5          │ + num ) * id $      │ REDUCE F -> id  (prod 6)
 4     │ 0 ( 4 F 3           │ + num ) * id $      │ REDUCE T -> F  (prod 4)
 5     │ 0 ( 4 T 2           │ + num ) * id $      │ REDUCE E -> T  (prod 2)
 6     │ 0 ( 4 E 9           │ + num ) * id $      │ SHIFT  '+'  -> estado 7
 7     │ 0 ( 4 E 9 + 7       │ num ) * id $        │ SHIFT  'num'  -> estado 6
 8     │ 0 ( 4 E 9 + 7 num 6 │ ) * id $            │ REDUCE F -> num  (prod 7)
 9     │ 0 ( 4 E 9 + 7 F 3   │ ) * id $            │ REDUCE T -> F  (prod 4)
 10    │ 0 ( 4 E 9 + 7 T 10  │ ) * id $            │ REDUCE E -> E + T  (prod 1)
 11    │ 0 ( 4 E 9           │ ) * id $            │ SHIFT  ')'  -> estado 12
 12    │ 0 ( 4 E 9 ) 12      │ * id $              │ REDUCE F -> ( E )  (prod 5)
 13    │ 0 F 3               │ * id $              │ REDUCE T -> F  (prod 4)
 14    │ 0 T 2               │ * id $              │ SHIFT  '*'  -> estado 8
 15    │ 0 T 2 * 8           │ id $                │ SHIFT  'id'  -> estado 5
 16    │ 0 T 2 * 8 id 5      │ $                   │ REDUCE F -> id  (prod 6)
 17    │ 0 T 2 * 8 F 11      │ $                   │ REDUCE T -> T * F  (prod 3)
 18    │ 0 T 2               │ $                   │ REDUCE E -> T  (prod 2)
 19    │ 0 E 1               │ $                   │ ACEITAR

  Resultado: ACEITO
```

**Análise:** A redução `E -> E + T` (passo 10) ocorre dentro dos parênteses, antes de `T -> T * F` (passo 17), invertendo a ordem natural de precedência.

---

## Caso 4 — Erro de sintaxe: `id +`

**Comando:**
```bash
python main.py "id +"
```

**Saída:**
```
════════════════════════════════════════════════════════════
  Entrada: id +
════════════════════════════════════════════════════════════
  Tokens : id + $

[ERRO DE SINTAXE]
Erro de sintaxe no passo 6: estado 7, lookahead '$'.
  Pilha: 0 E 1 + 7
  Entrada restante: $

  Resultado: REJEITADO
```

**Análise:** Após consumir `id +`, o parser está no estado 7 aguardando um operando para completar a produção `E -> E + T`. O `$` (fim de entrada) não é válido nesse estado, e o simulador reporta o erro com a pilha e o lookahead exatos.

---

## Caso 5 — Erro léxico: `id @ num`

**Comando:**
```bash
python main.py "id @ num"
```

**Saída:**
```
════════════════════════════════════════════════════════════
  Entrada: id @ num
════════════════════════════════════════════════════════════
[ERRO LÉXICO] Token inválido: '@'. Tokens aceitos: (, ), *, +, id, num

```

**Análise:** O lexer detecta o token `@` antes de o parser ser invocado, reportando um erro léxico imediato com a lista de tokens válidos.

---

## Resumo dos Casos de Teste

| # | Entrada | Resultado |
|---|---------|-----------|
| 1 | `id + num` | ACEITO (10 passos) |
| 2 | `id + num * id` | ACEITO — `*` reduzido antes de `+` (14 passos) |
| 3 | `( id + num ) * id` | ACEITO — parênteses invertem precedência (19 passos) |
| 4 | `id +` | REJEITADO — erro de sintaxe: `$` inesperado no estado 7 |
| 5 | `id @ num` | REJEITADO — erro léxico: token `@` inválido |
