"""
Gramática de expressões aritméticas usada pelo simulador Shift-Reduce.

Produções:
  0: E' -> E          (produção aumentada, usada internamente pelo LR)
  1: E  -> E + T
  2: E  -> T
  3: T  -> T * F
  4: T  -> F
  5: F  -> ( E )
  6: F  -> id
  7: F  -> num
"""

# Cada produção é (LHS, [RHS...])
PRODUCTIONS: list[tuple[str, list[str]]] = [
    ("E'", ["E"]),           # 0 — aumentada
    ("E",  ["E", "+", "T"]), # 1
    ("E",  ["T"]),           # 2
    ("T",  ["T", "*", "F"]), # 3
    ("T",  ["F"]),           # 4
    ("F",  ["(", "E", ")"]), # 5
    ("F",  ["id"]),          # 6
    ("F",  ["num"]),         # 7
]

TERMINALS: set[str] = {"id", "num", "+", "*", "(", ")", "$"}
NON_TERMINALS: set[str] = {"E'", "E", "T", "F"}


def lhs(prod_id: int) -> str:
    """Retorna o não-terminal do lado esquerdo da produção prod_id."""
    return PRODUCTIONS[prod_id][0]


def rhs(prod_id: int) -> list[str]:
    """Retorna a sequência de símbolos do lado direito da produção prod_id."""
    return PRODUCTIONS[prod_id][1]


def rhs_length(prod_id: int) -> int:
    """Retorna o número de símbolos no lado direito da produção prod_id."""
    return len(PRODUCTIONS[prod_id][1])


def production_str(prod_id: int) -> str:
    """Retorna a produção formatada como 'LHS -> sym1 sym2 ...'."""
    l, r = PRODUCTIONS[prod_id]
    return f"{l} -> {' '.join(r)}"
