"""
Lexer para o simulador Shift-Reduce.

Converte uma string de tokens separados por espaços em uma lista de terminais
aceitos pela gramática aritmética. O marcador de fim-de-entrada '$' é
adicionado automaticamente ao final da lista.

Tokens válidos: id  num  +  *  (  )
"""

from grammar import TERMINALS


class LexError(Exception):
    """Lançada quando a entrada contém um token não reconhecido."""


def tokenize(source: str) -> list[str]:
    """
    Transforma *source* em uma lista de tokens terminada por '$'.

    Exemplo:
        tokenize("id + num * id")
        -> ['id', '+', 'num', '*', 'id', '$']

    Lança LexError se algum token não pertencer ao vocabulário da gramática.
    """
    raw = source.strip().split()
    if not raw:
        raise LexError("Entrada vazia: forneça ao menos um token.")

    valid = TERMINALS - {"$"}   # '$' não pode ser digitado pelo usuário
    tokens: list[str] = []
    for tok in raw:
        if tok == "$":
            raise LexError(
                "O marcador '$' é reservado e não pode constar na entrada."
            )
        if tok not in valid:
            raise LexError(
                f"Token inválido: '{tok}'. "
                f"Tokens aceitos: {', '.join(sorted(valid))}"
            )
        tokens.append(tok)

    tokens.append("$")
    return tokens
