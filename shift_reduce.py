"""
Motor Shift-Reduce — implementa o algoritmo de parsing LR usando as tabelas
ACTION e GOTO definidas em parse_table.py.

A classe ShiftReduceParser mantém duas estruturas paralelas:
  state_stack  — pilha de estados inteiros usada internamente pelo LR.
  symbol_stack — pilha de símbolos (terminais ou não-terminais) para exibição.

A cada passo, o par (pilha, entrada restante, ação) é registrado em self.steps
e impresso em formato tabular ao final da análise.
"""

from dataclasses import dataclass
from grammar import lhs, rhs_length, production_str
from parse_table import ACTION, GOTO


class ParseError(Exception):
    """Lançada quando a análise encontra um erro de sintaxe."""


@dataclass
class Step:
    number: int
    stack_display: str   # pilha formatada para exibição
    input_rest: str      # tokens ainda não consumidos
    action: str          # descrição da ação executada


class ShiftReduceParser:
    """
    Simulador de parsing LR (Shift-Reduce).

    Uso:
        parser = ShiftReduceParser(tokens)
        parser.parse()
        parser.print_trace()
    """

    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.state_stack: list[int] = [0]
        self.symbol_stack: list[str] = []
        self.steps: list[Step] = []

    # ------------------------------------------------------------------
    # Propriedades auxiliares
    # ------------------------------------------------------------------

    def _top_state(self) -> int:
        return self.state_stack[-1]

    def _stack_display(self) -> str:
        """
        Formata a pilha como  '0 sym1 1 sym2 2 ...'  (estado e símbolo
        alternados), conforme a notação padrão de livros de compiladores.
        """
        parts: list[str] = [str(self.state_stack[0])]
        for sym, state in zip(self.symbol_stack, self.state_stack[1:]):
            parts.append(sym)
            parts.append(str(state))
        return " ".join(parts)

    def _input_display(self, pos: int) -> str:
        return " ".join(self.tokens[pos:])

    # ------------------------------------------------------------------
    # Loop principal
    # ------------------------------------------------------------------

    def parse(self) -> list[Step]:
        """
        Executa a análise Shift-Reduce até ACEITAR ou encontrar um erro.
        Retorna a lista de passos registrados.
        """
        pos = 0
        step_num = 1

        while True:
            state = self._top_state()
            lookahead = self.tokens[pos]
            key = (state, lookahead)

            stack_disp = self._stack_display()
            input_disp = self._input_display(pos)

            if key not in ACTION:
                raise ParseError(
                    f"Erro de sintaxe no passo {step_num}: "
                    f"estado {state}, lookahead '{lookahead}'.\n"
                    f"  Pilha: {stack_disp}\n"
                    f"  Entrada restante: {input_disp}"
                )

            action_code = ACTION[key]

            if action_code == "acc":
                self.steps.append(Step(step_num, stack_disp, input_disp, "ACEITAR"))
                break

            elif action_code.startswith("s"):
                next_state = int(action_code[1:])
                action_desc = f"SHIFT  '{lookahead}'  -> estado {next_state}"
                self.steps.append(Step(step_num, stack_disp, input_disp, action_desc))
                self.symbol_stack.append(lookahead)
                self.state_stack.append(next_state)
                pos += 1

            elif action_code.startswith("r"):
                prod_id = int(action_code[1:])
                prod_len = rhs_length(prod_id)
                prod_lhs = lhs(prod_id)
                prod_desc = production_str(prod_id)
                action_desc = f"REDUCE {prod_desc}  (prod {prod_id})"
                self.steps.append(Step(step_num, stack_disp, input_disp, action_desc))

                # Remove prod_len símbolos e estados da pilha
                for _ in range(prod_len):
                    self.symbol_stack.pop()
                    self.state_stack.pop()

                # Empilha o não-terminal resultante e o estado de GOTO
                goto_key = (self._top_state(), prod_lhs)
                if goto_key not in GOTO:
                    raise ParseError(
                        f"Entrada ausente em GOTO{goto_key} após reduce."
                    )
                self.symbol_stack.append(prod_lhs)
                self.state_stack.append(GOTO[goto_key])

            step_num += 1

        return self.steps

    # ------------------------------------------------------------------
    # Formatação da saída
    # ------------------------------------------------------------------

    def print_trace(self) -> None:
        """Imprime a tabela de passos em formato legível."""
        if not self.steps:
            print("(nenhum passo registrado — execute parse() primeiro)")
            return

        # Calcula larguras de coluna dinamicamente
        w_step   = max(len("Passo"), max(len(str(s.number))       for s in self.steps))
        w_stack  = max(len("Pilha"), max(len(s.stack_display)     for s in self.steps))
        w_input  = max(len("Entrada"), max(len(s.input_rest)      for s in self.steps))
        w_action = max(len("Ação"),    max(len(s.action)          for s in self.steps))

        sep = (
            f"{'─' * (w_step + 2)}"
            f"┼{'─' * (w_stack  + 2)}"
            f"┼{'─' * (w_input  + 2)}"
            f"┼{'─' * (w_action + 2)}"
        )
        header = (
            f" {'Passo':<{w_step}} "
            f"│ {'Pilha':<{w_stack}} "
            f"│ {'Entrada':<{w_input}} "
            f"│ {'Ação':<{w_action}} "
        )

        print(header)
        print(sep)
        for s in self.steps:
            print(
                f" {str(s.number):<{w_step}} "
                f"│ {s.stack_display:<{w_stack}} "
                f"│ {s.input_rest:<{w_input}} "
                f"│ {s.action:<{w_action}} "
            )

    def export_csv(self, path: str) -> None:
        """
        Exporta o trace para um arquivo CSV com colunas:
        Passo, Pilha, Entrada, Ação.

        Uso: parser.export_csv("trace.csv")
        """
        import csv

        if not self.steps:
            raise RuntimeError("Nenhum passo para exportar — execute parse() primeiro.")

        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["Passo", "Pilha", "Entrada", "Ação"])
            for s in self.steps:
                writer.writerow([s.number, s.stack_display, s.input_rest, s.action])
