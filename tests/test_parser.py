"""
Testes automatizados para o simulador Shift-Reduce.
Execute com: pytest tests/test_parser.py -v
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lexer import tokenize, LexError
from shift_reduce import ShiftReduceParser, ParseError


# ── Helpers ──────────────────────────────────────────────────────────────────

def parse(source: str):
    tokens = tokenize(source)
    p = ShiftReduceParser(tokens)
    return p.parse()


def last_action(source: str) -> str:
    steps = parse(source)
    return steps[-1].action


# ── Casos que devem ser aceitos ───────────────────────────────────────────────

class TestAceitos:
    def test_identificador_simples(self):
        assert last_action("id") == "ACEITAR"

    def test_numero_simples(self):
        assert last_action("num") == "ACEITAR"

    def test_soma_simples(self):
        assert last_action("id + num") == "ACEITAR"

    def test_produto_simples(self):
        assert last_action("num * id") == "ACEITAR"

    def test_precedencia_multiplicacao(self):
        # Verifica que a gramática trata * com maior precedência que +
        steps = parse("id + num * id")
        assert steps[-1].action == "ACEITAR"
        # O primeiro REDUCE com prod 3 (T -> T * F) deve ocorrer antes do REDUCE com prod 1 (E -> E + T)
        actions = [s.action for s in steps]
        idx_mul = next(i for i, a in enumerate(actions) if "prod 3" in a)
        idx_add = next(i for i, a in enumerate(actions) if "prod 1" in a)
        assert idx_mul < idx_add

    def test_parenteses(self):
        assert last_action("( id + num ) * id") == "ACEITAR"

    def test_parenteses_aninhados(self):
        assert last_action("( id * ( num + id ) )") == "ACEITAR"

    def test_expressao_maior(self):
        assert last_action("id + num * id + id") == "ACEITAR"


# ── Casos que devem gerar ParseError ─────────────────────────────────────────

class TestErroSintaxe:
    def test_operador_incompleto(self):
        with pytest.raises(ParseError):
            parse("id +")

    def test_operador_inicial(self):
        with pytest.raises(ParseError):
            parse("+ id")

    def test_parentese_nao_fechado(self):
        with pytest.raises(ParseError):
            parse("( id + num")

    def test_parentese_nao_aberto(self):
        with pytest.raises(ParseError):
            parse("id + num )")

    def test_operadores_consecutivos(self):
        with pytest.raises(ParseError):
            parse("id + * num")


# ── Casos que devem gerar LexError ───────────────────────────────────────────

class TestErroLexico:
    def test_token_invalido(self):
        with pytest.raises(LexError):
            tokenize("id @ num")

    def test_token_reservado_dolar(self):
        with pytest.raises(LexError):
            tokenize("id + $")

    def test_entrada_vazia(self):
        with pytest.raises(LexError):
            tokenize("")

    def test_identificador_com_numero(self):
        with pytest.raises(LexError):
            tokenize("abc123")


# ── Verificação do trace ──────────────────────────────────────────────────────

class TestTrace:
    def test_primeiro_passo_eh_shift(self):
        steps = parse("id + num")
        assert steps[0].action.startswith("SHIFT")

    def test_ultimo_passo_eh_aceitar(self):
        steps = parse("id + num")
        assert steps[-1].action == "ACEITAR"

    def test_pilha_inicial_contem_estado_zero(self):
        steps = parse("id")
        assert steps[0].stack_display.startswith("0")

    def test_numero_de_passos_soma_simples(self):
        # "id + num" deve produzir exatamente 10 passos (verificado manualmente)
        steps = parse("id + num")
        assert len(steps) == 10
