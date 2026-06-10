"""
Tabelas ACTION e GOTO para o parser SLR(1) da gramática aritmética.

Gramática:
  0: E' -> E
  1: E  -> E + T
  2: E  -> T
  3: T  -> T * F
  4: T  -> F
  5: F  -> ( E )
  6: F  -> id
  7: F  -> num

Convenção de valores em ACTION:
  "sN"  — Shift: empilha estado N
  "rN"  — Reduce: aplica produção N
  "acc" — Aceitar (Accept)
  Ausência de chave — Erro de sintaxe

Há 13 estados (0–12), derivados da construção canônica de itens LR(0)
com conjuntos FOLLOW para as decisões de Reduce (SLR).
"""

# ACTION[(estado, terminal)] -> "sN" | "rN" | "acc"
ACTION: dict[tuple[int, str], str] = {
    # Estado 0: itens iniciais
    (0, "id"):  "s5",
    (0, "num"): "s6",
    (0, "("):   "s4",

    # Estado 1: E' -> E .  e  E -> E . + T
    (1, "+"):   "s7",
    (1, "$"):   "acc",

    # Estado 2: E -> T .  e  T -> T . * F
    (2, "+"):   "r2",
    (2, "*"):   "s8",
    (2, ")"):   "r2",
    (2, "$"):   "r2",

    # Estado 3: T -> F .
    (3, "+"):   "r4",
    (3, "*"):   "r4",
    (3, ")"):   "r4",
    (3, "$"):   "r4",

    # Estado 4: F -> ( . E )  — mesmos shifts que estado 0
    (4, "id"):  "s5",
    (4, "num"): "s6",
    (4, "("):   "s4",

    # Estado 5: F -> id .
    (5, "+"):   "r6",
    (5, "*"):   "r6",
    (5, ")"):   "r6",
    (5, "$"):   "r6",

    # Estado 6: F -> num .
    (6, "+"):   "r7",
    (6, "*"):   "r7",
    (6, ")"):   "r7",
    (6, "$"):   "r7",

    # Estado 7: E -> E + . T
    (7, "id"):  "s5",
    (7, "num"): "s6",
    (7, "("):   "s4",

    # Estado 8: T -> T * . F
    (8, "id"):  "s5",
    (8, "num"): "s6",
    (8, "("):   "s4",

    # Estado 9: F -> ( E . )  e  E -> E . + T
    (9, "+"):   "s7",
    (9, ")"):   "s12",

    # Estado 10: E -> E + T .  e  T -> T . * F
    (10, "+"):  "r1",
    (10, "*"):  "s8",
    (10, ")"):  "r1",
    (10, "$"):  "r1",

    # Estado 11: T -> T * F .
    (11, "+"):  "r3",
    (11, "*"):  "r3",
    (11, ")"):  "r3",
    (11, "$"):  "r3",

    # Estado 12: F -> ( E ) .
    (12, "+"):  "r5",
    (12, "*"):  "r5",
    (12, ")"):  "r5",
    (12, "$"):  "r5",
}

# GOTO[(estado, nao_terminal)] -> estado_destino
GOTO: dict[tuple[int, str], int] = {
    # A partir do estado 0
    (0, "E"):  1,
    (0, "T"):  2,
    (0, "F"):  3,

    # A partir do estado 4 (dentro de parênteses)
    (4, "E"):  9,
    (4, "T"):  2,
    (4, "F"):  3,

    # A partir do estado 7 (após E +)
    (7, "T"):  10,
    (7, "F"):  3,

    # A partir do estado 8 (após T *)
    (8, "F"):  11,
}
